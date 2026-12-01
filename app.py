"""
Akıllı Lojistik Rota Optimizasyonu - Flask Backend
OSTİM Teknik Üniversitesi Lojistik & CS50 AI Rotalama Projesi
"""

import sys
import os
import json

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from core.osrm_client import get_distance_matrix, get_route_geometry
from core.optimizer import optimize_route
from core.cvrp_optimizer import solve_cvrp_clarke_wright, check_cargo_vehicle_compatibility, check_continuous_road_connectivity
from core.multimodal_optimizer import evaluate_3leg_multimodal_chain, calculate_chargeable_weight
from data.sample_data import SAMPLE_LOCATIONS, VEHICLE_PROFILES
from data.multimodal_data import DOMESTIC_HUBS, GLOBAL_DESTINATIONS

app = Flask(__name__)
CORS(app)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/hizli-hesapla")
def hizli_hesapla():
    """Bağımsız sade A->B nokta mesafe, süre, CO2 ve yakıt hesaplama sayfası."""
    page_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hizli_hesapla.html")
    return send_file(page_path)


@app.route("/api/world-points", methods=["GET"])
def get_world_points():
    """
    Hızlı Hesapla sayfası için depolar, OurAirports havalimanları ve
    NGA Pub. 150 dünya limanlarını döner. `?q=` parametresi verilirse tüm
    3.662 Pub. 150 limanı ve tüm havalimanları içinde arama yapar.
    """
    base_dir = os.path.dirname(os.path.abspath(__file__))
    query = (request.args.get("q") or "").strip().lower()
    kind_filter = (request.args.get("kind") or "all").strip().lower()

    depots = []
    for loc in SAMPLE_LOCATIONS:
        depots.append({
            "id": loc["id"],
            "name": loc["name"],
            "city": "Ankara",
            "country_code": "TR",
            "country": "Türkiye",
            "lat": loc["lat"],
            "lng": loc["lng"],
            "type": "depot" if loc.get("type") == "depot" else "depot",
            "size": "L"
        })

    airports = []
    apt_path = os.path.join(base_dir, "data", "world_airports.json")
    if os.path.exists(apt_path):
        with open(apt_path, "r", encoding="utf-8") as f:
            airports = json.load(f)

    ports = []
    wpi_path = os.path.join(base_dir, "data", "world_ports_pub150.json")
    if os.path.exists(wpi_path):
        with open(wpi_path, "r", encoding="utf-8") as f:
            all_ports = json.load(f)
        if query:
            ports = [
                p for p in all_ports
                if query in p.get("name", "").lower()
                or query in p.get("country", "").lower()
                or query in p.get("country_code", "").lower()
            ][:150]
        else:
            # Varsayılan açılışta tüm L (Büyük) ve M (Orta) + Türkiye limanları
            ports = [
                p for p in all_ports
                if p.get("size") in ("L", "M") or p.get("country_code") == "TR"
            ]

    if query:
        depots = [d for d in depots if query in d["name"].lower() or query in d["city"].lower()]
        airports = [
            a for a in airports
            if query in a.get("name", "").lower()
            or query in a.get("city", "").lower()
            or query in a.get("iata", "").lower()
            or query in a.get("country", "").lower()
        ][:150]

    points = []
    if kind_filter in ("all", "depot"):
        points.extend(depots)
    if kind_filter in ("all", "airport"):
        points.extend(airports)
    if kind_filter in ("all", "port"):
        points.extend(ports)

    return jsonify({
        "success": True,
        "count": len(points),
        "points": points
    })


@app.route("/api/sample-data", methods=["GET"])
def get_sample_data():
    """Örnek Ankara lojistik duraklarını ve araç profillerini döner."""
    return jsonify({
        "success": True,
        "locations": SAMPLE_LOCATIONS,
        "vehicles": VEHICLE_PROFILES,
        "global_destinations": GLOBAL_DESTINATIONS,
        "domestic_hubs": DOMESTIC_HUBS
    })


@app.route("/api/equipment-specs", methods=["GET"])
def get_equipment_specs():
    """PDF teknik şartnamesindeki ekipman ve ücretlendirilebilir ağırlık verilerini döner."""
    specs_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "equipment_specs.json")
    try:
        with open(specs_path, "r", encoding="utf-8") as f:
            specs = json.load(f)
        return jsonify({"success": True, "data": specs})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/multimodal-compare", methods=["POST"])
def multimodal_compare():
    """
    3 Bacaklı Çok Modlu (Multimodal / Intermodal) Taşımacılık Zinciri Karar Motoru.
    Örn: Ankara OSTİM -> Mersin Limanı -> Port of Melbourne -> Melbourne Adresi
    """
    try:
        data = request.get_json() or {}
        origin = data.get("origin", {"name": "OSTİM Lojistik Merkezi (Ankara)", "lat": 39.9725, "lng": 32.7483})
        destination_id = data.get("destination_id", "dest_melbourne")
        weight_kg = data.get("weight_kg", 24000)
        volume_m3 = data.get("volume_m3", 80)
        preferred_mode = data.get("preferred_mode", "sea_container")

        result = evaluate_3leg_multimodal_chain(
            origin=origin,
            destination_id=destination_id,
            gross_weight_kg=weight_kg,
            volume_m3=volume_m3,
            preferred_mode=preferred_mode
        )

        return jsonify(result)

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route("/api/optimize", methods=["POST"])
def optimize():
    """
    Rotalama ve Optimizasyon Uç Noktası.
    mode: 'single' (Tek Araç TSP) veya 'cvrp' (Kapasiteli Çoklu Araç Filosu)
    """
    try:
        data = request.get_json() or {}
        locations = data.get("locations", [])
        roundtrip = data.get("roundtrip", True)
        vehicle_id = data.get("vehicle_id", "truck_standard")
        mode = data.get("mode", "cvrp")

        if len(locations) < 2:
            return jsonify({
                "success": False,
                "error": "Optimizasyon için en az 1 Depo ve 1 Teslimat Noktası gereklidir."
            }), 400

        # KESİNTİSİZ KARAYOLU BAĞLANTISI VE DENİZAŞIRI KONTROLÜ
        # Eğer duraklardan biri denizaşırı/okyanus aşırı ise tır ile sevk otomatik olarak reddedilir!
        depot = next((loc for loc in locations if loc.get("type") == "depot"), locations[0])
        deliveries = [loc for loc in locations if loc != depot]

        is_connected, disconnected_stop, reject_reason = check_continuous_road_connectivity(depot, deliveries)
        if not is_connected:
            return jsonify({
                "success": False,
                "error_type": "OVERSEAS_REJECTED",
                "overseas_stop": disconnected_stop,
                "error": reject_reason,
                "suggested_tab": "multimodal",
                "message": reject_reason
            }), 400

        coords = [[loc["lat"], loc["lng"]] for loc in locations]

        # 1. Mesafe ve Süre Matrisini Al (OSRM / Haversine Fallback)
        matrix_result = get_distance_matrix(coords)
        dist_matrix = matrix_result["distances"]
        source = matrix_result["source"]

        # MOD 1: CVRP (Kapasiteli Çoklu Araç / Filo Rotalama)
        if mode == "cvrp":
            assigned_routes = solve_cvrp_clarke_wright(
                locations=locations,
                distance_matrix=dist_matrix,
                available_vehicles=VEHICLE_PROFILES,
                roundtrip=roundtrip
            )

            fleet_output = []
            total_fleet_dist = 0
            total_fleet_dur_min = 0
            total_fleet_fuel = 0

            for route_info in assigned_routes:
                sub_indices = route_info["stops_indices"]
                sub_coords = [coords[idx] for idx in sub_indices]
                ordered_locs = [locations[idx] for idx in sub_indices]

                geom_result = get_route_geometry(sub_coords)
                dist_km = geom_result.get("distance_km", round(route_info["sub_cost_meters"] / 1000, 2))
                dur_min = geom_result.get("duration_min", 0)

                vehicle = route_info["vehicle"]
                fuel_l = round((dist_km / 100.0) * vehicle["fuel_consumption_per_100km"], 2)

                total_fleet_dist += dist_km
                total_fleet_dur_min += dur_min
                total_fleet_fuel += fuel_l

                fleet_output.append({
                    "route_id": route_info["route_id"],
                    "vehicle": vehicle,
                    "color": route_info["color"],
                    "stops": ordered_locs,
                    "geojson": geom_result.get("geojson"),
                    "distance_km": dist_km,
                    "duration_min": dur_min,
                    "duration_hours": round(dur_min / 60, 2),
                    "fuel_liters": fuel_l,
                    "total_weight_kg": route_info["total_weight_kg"],
                    "total_volume_m3": route_info["total_volume_m3"],
                    "weight_utilization_pct": route_info["weight_utilization_pct"],
                    "volume_utilization_pct": route_info["volume_utilization_pct"],
                    "has_frigo": route_info["has_frigo"],
                    "has_heavy": route_info["has_heavy"]
                })

            total_cargo_w = sum(loc.get("cargo", {}).get("weight_kg", 0) if loc.get("cargo") else 0 for loc in locations)
            total_cargo_v = sum(loc.get("cargo", {}).get("volume_m3", 0) if loc.get("cargo") else 0 for loc in locations)

            return jsonify({
                "success": True,
                "mode": "cvrp",
                "fleet_routes": fleet_output,
                "summary": {
                    "total_distance_km": round(total_fleet_dist, 2),
                    "total_duration_min": round(total_fleet_dur_min, 1),
                    "total_duration_hours": round(total_fleet_dur_min / 60, 2),
                    "total_fuel_liters": round(total_fleet_fuel, 2),
                    "total_weight_kg": total_cargo_w,
                    "total_volume_m3": total_cargo_v,
                    "vehicles_dispatched": len(fleet_output),
                    "routing_source": "OSRM (Gerçek Yol)" if source == "osrm" else "Haversine Simülasyonu",
                    "optimization_method": "Clarke-Wright Savings + CS50 AI 2-Opt Tour Search"
                }
            })

        # MOD 2: TEK ARAÇ TSP
        route_indices, cost, method = optimize_route(dist_matrix, roundtrip=roundtrip)

        ordered_locations = [locations[idx] for idx in route_indices]
        ordered_coords = [coords[idx] for idx in route_indices]

        geometry_result = get_route_geometry(ordered_coords)
        selected_vehicle = next((v for v in VEHICLE_PROFILES if v["id"] == vehicle_id), VEHICLE_PROFILES[0])
        total_distance_km = geometry_result.get("distance_km", round(cost / 1000, 2))
        total_duration_min = geometry_result.get("duration_min", 0)
        fuel_liters = round((total_distance_km / 100.0) * selected_vehicle["fuel_consumption_per_100km"], 2)

        total_weight_kg = sum(loc.get("cargo", {}).get("weight_kg", 0) if loc.get("cargo") else 0 for loc in locations)
        total_volume_m3 = sum(loc.get("cargo", {}).get("volume_m3", 0) if loc.get("cargo") else 0 for loc in locations)

        return jsonify({
            "success": True,
            "mode": "single",
            "route_indices": route_indices,
            "ordered_locations": ordered_locations,
            "geojson": geometry_result.get("geojson"),
            "summary": {
                "total_distance_km": total_distance_km,
                "total_duration_min": total_duration_min,
                "total_duration_hours": round(total_duration_min / 60, 2),
                "optimization_method": method,
                "routing_source": "OSRM (Gerçek Yol)" if geometry_result.get("source") == "osrm" else "Haversine Simülasyonu",
                "estimated_fuel_liters": fuel_liters,
                "total_weight_kg": total_weight_kg,
                "total_volume_m3": total_volume_m3,
                "vehicle_name": selected_vehicle["name"],
                "roundtrip": roundtrip
            }
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
