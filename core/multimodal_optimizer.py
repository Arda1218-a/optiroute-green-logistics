"""
Çok Modlu (Multimodal / Intermodal) Taşımacılık ve Yeşil Lojistik Karar Motoru
OSTİM Teknik Lojistik Bölümü Müfredatına ve equipment_specs.json Standartlarına Uygun (Faz 4+)

Özellikler:
1. 3 Bacaklı Rota Zinciri (Ön Taşıma -> Ana Deniz/Hava Taşıma -> Son Taşıma)
2. Denizaşırı / Kıtalararası Kesintisiz Karayolu Yoksa "Karayolunu Reddetme" Kuralı
3. Konteyner Dorsesi (Şasi) Otomatik Atama Kuralı
4. Ücretlendirilebilir Ağırlık (Chargeable Weight: 1m3 = 333kg Karayolu, 1m3 = 1000kg Denizyolu, 1m3 = 167kg Havayolu)
5. EN 16258 Standardında CO2 Karbon Ayak İzi ve Ağaç Denklemi
"""

from core.osrm_client import haversine_distance
from data.multimodal_data import DOMESTIC_HUBS, GLOBAL_DESTINATIONS, EMISSION_FACTORS, COST_FACTORS


def calculate_chargeable_weight(gross_weight_kg, volume_m3, mode="road"):
    """
    equipment_specs.json kurallarına göre Ücretlendirilebilir Ağırlık (Chargeable Weight) hesaplar.
    """
    gross_weight_kg = float(gross_weight_kg)
    volume_m3 = float(volume_m3)

    if mode == "road":
        volumetric_weight = volume_m3 * 333.0
        ratio_desc = "1 m³ = 333 kg (Karayolu FTL/LTL Standart)"
    elif mode == "sea":
        volumetric_weight = volume_m3 * 1000.0
        ratio_desc = "1 m³ = 1.000 kg (1 Ton - Denizyolu W/M Standart)"
    elif mode == "air":
        volumetric_weight = volume_m3 * 167.0
        ratio_desc = "1 m³ = 167 kg (IATA Hava Kargo Standart)"
    else:
        volumetric_weight = gross_weight_kg
        ratio_desc = "Doğrudan Brüt Ağırlık"

    chargeable_weight = max(gross_weight_kg, volumetric_weight)
    is_volumetric_billed = volumetric_weight > gross_weight_kg

    return {
        "gross_weight_kg": round(gross_weight_kg, 1),
        "volume_m3": round(volume_m3, 1),
        "volumetric_weight_kg": round(volumetric_weight, 1),
        "chargeable_weight_kg": round(chargeable_weight, 1),
        "chargeable_weight_ton": round(chargeable_weight / 1000.0, 2),
        "is_volumetric_billed": is_volumetric_billed,
        "ratio_desc": ratio_desc,
        "billed_basis": "Hacimsel Ağırlık (Ekipman Erken Doldu)" if is_volumetric_billed else "Brüt Ağırlık"
    }


def find_nearest_departure_hub(origin_coord, hub_type="port"):
    """Çıkış konumuna en yakın liman veya havalimanını tespit eder."""
    if hub_type == "port":
        hubs = DOMESTIC_HUBS["ports"]
    elif hub_type == "airport":
        hubs = DOMESTIC_HUBS["airports"]
    else:
        hubs = DOMESTIC_HUBS["rail_terminals"]

    best_hub = None
    min_dist = float("inf")

    for h in hubs:
        d = haversine_distance(origin_coord, [h["lat"], h["lng"]])
        if d < min_dist:
            min_dist = d
            best_hub = h

    return best_hub, round(min_dist / 1000.0, 1)


def evaluate_3leg_multimodal_chain(origin, destination_id, gross_weight_kg=24000, volume_m3=80, preferred_mode="sea_container"):
    """
    3 Bacaklı Küresel Rota Zincirini Oluşturur:
    1. Bacak: Ön Taşıma (Pre-Carriage: Depo -> Çıkış Limanı/Havalimanı) - Konteyner Şasi ile
    2. Bacak: Ana Taşıma (Main Carriage: Liman -> Liman veya Havalimanı -> Havalimanı)
    3. Bacak: Son Taşıma (On-Carriage: Varış Limanı/Havalimanı -> Varış Adresi) - Konteyner Şasi ile
    """
    dest = next((d for d in GLOBAL_DESTINATIONS if d["id"] == destination_id), GLOBAL_DESTINATIONS[0])
    origin_coord = [origin.get("lat", 39.9725), origin.get("lng", 32.7483)]

    # 1. KONTROL: KESİNTİSİZ KARAYOLU BAĞLANTISI KONTROLÜ
    # Eğer hedef denizaşırı/okyanus ötesiyse ve kullanıcı sadece karayolu isterse SİSTEM REDDEDER!
    is_overseas = dest.get("is_overseas", False)

    # -------------------------------------------------------------
    # 3 BACAKLI ZİNCİR 1: DENİZYOLU + KONTEYNER ŞASİ (RO-RO / FCL)
    # -------------------------------------------------------------
    dep_port, pre_road_km = find_nearest_departure_hub(origin_coord, "port")
    entry_port = dest["entry_port"]

    sea_nm = entry_port["nautical_miles_from_mersin"]
    sea_km = round(sea_nm * 1.852, 1)  # Deniz mili -> km
    sea_days = entry_port["sea_transit_days"]
    sea_hours = sea_days * 24

    on_road_km = dest["last_mile_km"]

    # Ücretlendirilebilir ağırlıklar
    cw_pre = calculate_chargeable_weight(gross_weight_kg, volume_m3, "road")
    cw_sea = calculate_chargeable_weight(gross_weight_kg, volume_m3, "sea")
    cw_on = calculate_chargeable_weight(gross_weight_kg, volume_m3, "road")

    # Bacak 1: Ön Taşıma
    leg1_sea = {
        "leg_number": 1,
        "name": "Ön Taşıma (Pre-Carriage)",
        "mode": "Karayolu (Konteyner Şasisi)",
        "icon": "fa-truck-front",
        "equipment": "Konteyner Dorsesi (Şasi) - 40' HC Şasi",
        "equipment_note": "equipment_specs kuralı: Liman transferi için otomatik Konteyner Şasisi tahsis edildi.",
        "from_node": f"{origin['name']}",
        "to_node": f"{dep_port['name']} ({dep_port['city']})",
        "from_coord": origin_coord,
        "to_coord": [dep_port["lat"], dep_port["lng"]],
        "distance_km": pre_road_km,
        "duration_hours": round(pre_road_km / 65.0 + 2.0, 1),
        "cost_tl": round(pre_road_km * cw_pre["chargeable_weight_ton"] * COST_FACTORS["road_chassis"] + 1500, 2),
        "co2_kg": round((pre_road_km * cw_pre["chargeable_weight_ton"] * EMISSION_FACTORS["road_chassis"]) / 1000.0, 1),
        "chargeable_weight": cw_pre
    }

    # Bacak 2: Ana Taşıma
    leg2_sea = {
        "leg_number": 2,
        "name": "Ana Taşıma (Main Carriage)",
        "mode": "Denizyolu Okyanus Konteyner Gemisi (FCL / LCL)",
        "icon": "fa-ship",
        "equipment": "40' High Cube Konteyner (76.3 m³, 28.500 kg Kapasite)",
        "equipment_note": "Kıtalararası deniz aşırı konteyner taşımacılığı.",
        "from_node": f"{dep_port['name']}",
        "to_node": f"{entry_port['name']} ({dest['country']})",
        "from_coord": [dep_port["lat"], dep_port["lng"]],
        "to_coord": [entry_port["lat"], entry_port["lng"]],
        "distance_km": sea_km,
        "distance_nautical_miles": sea_nm,
        "duration_hours": sea_hours,
        "duration_days": sea_days,
        "cost_tl": round(sea_km * cw_sea["chargeable_weight_ton"] * COST_FACTORS["sea"] + 4500, 2),
        "co2_kg": round((sea_km * cw_sea["chargeable_weight_ton"] * EMISSION_FACTORS["sea_container"]) / 1000.0, 1),
        "chargeable_weight": cw_sea
    }

    # Bacak 3: Son Taşıma
    leg3_sea = {
        "leg_number": 3,
        "name": "Son Taşıma (On-Carriage / Last-Mile)",
        "mode": "Yerel Karayolu Dağıtımı",
        "icon": "fa-truck",
        "equipment": "Yerel Konteyner Şasisi / Kamyonet",
        "equipment_note": "Varış limanından son teslimat adresine nakliye.",
        "from_node": f"{entry_port['name']}",
        "to_node": f"{dest['name']} Nihai Teslimat Adresi",
        "from_coord": [entry_port["lat"], entry_port["lng"]],
        "to_coord": [dest["lat"], dest["lng"]],
        "distance_km": on_road_km,
        "duration_hours": round(on_road_km / 40.0 + 1.5, 1),
        "cost_tl": round(on_road_km * cw_on["chargeable_weight_ton"] * COST_FACTORS["road_chassis"] + 1200, 2),
        "co2_kg": round((on_road_km * cw_on["chargeable_weight_ton"] * EMISSION_FACTORS["road_chassis"]) / 1000.0, 1),
        "chargeable_weight": cw_on
    }

    total_sea_dist = round(leg1_sea["distance_km"] + leg2_sea["distance_km"] + leg3_sea["distance_km"], 1)
    total_sea_dur_days = round(sea_days + (leg1_sea["duration_hours"] + leg3_sea["duration_hours"]) / 24.0, 1)
    total_sea_cost = round(leg1_sea["cost_tl"] + leg2_sea["cost_tl"] + leg3_sea["cost_tl"], 2)
    total_sea_co2 = round(leg1_sea["co2_kg"] + leg2_sea["co2_kg"] + leg3_sea["co2_kg"], 1)

    sea_chain = {
        "corridor_id": "chain_sea_multimodal",
        "name": "3 Bacaklı Multimodal Denizyolu Zinciri (Ön Taşıma + Konteyner Gemisi + Son Taşıma)",
        "legs": [leg1_sea, leg2_sea, leg3_sea],
        "total_distance_km": total_sea_dist,
        "total_transit_days": total_sea_dur_days,
        "total_cost_tl": total_sea_cost,
        "total_co2_kg": total_sea_co2,
        "eco_score": "A+",
        "badge_color": "#10b981",
        "description": "En ekonomik ve karbon salınımı en düşük kıtalararası sevkiyat zinciri."
    }

    # -------------------------------------------------------------
    # 3 BACAKLI ZİNCİR 2: HAVAYOLU + KARAYOLU ZİNCİRİ (EXPRESS)
    # -------------------------------------------------------------
    dep_air, pre_air_km = find_nearest_departure_hub(origin_coord, "airport")
    entry_air = dest["entry_airport"]

    air_direct_km = round(haversine_distance([dep_air["lat"], dep_air["lng"]],
                                             [entry_air["lat"], entry_air["lng"]]) / 1000.0, 1)
    flight_hours = entry_air["flight_hours"]

    cw_air = calculate_chargeable_weight(gross_weight_kg, volume_m3, "air")

    leg1_air = {
        "leg_number": 1,
        "name": "Ön Taşıma (Havalimanı Kargo Besleme)",
        "mode": "Karayolu Ekspres Kamyon",
        "icon": "fa-truck-fast",
        "equipment": "Kamyon (10 Teker) / Ekspres Kamyonet",
        "equipment_note": "Depodan kargo terminaline teslimat.",
        "from_node": f"{origin['name']}",
        "to_node": f"{dep_air['name']}",
        "from_coord": origin_coord,
        "to_coord": [dep_air["lat"], dep_air["lng"]],
        "distance_km": pre_air_km,
        "duration_hours": round(pre_air_km / 60.0 + 1.0, 1),
        "cost_tl": round(pre_air_km * cw_pre["chargeable_weight_ton"] * COST_FACTORS["road"] + 1000, 2),
        "co2_kg": round((pre_air_km * cw_pre["chargeable_weight_ton"] * EMISSION_FACTORS["road_truck"]) / 1000.0, 1),
        "chargeable_weight": cw_pre
    }

    leg2_air = {
        "leg_number": 2,
        "name": "Ana Taşıma (Kıtalararası Uçuş)",
        "mode": "Geniş Gövde Kargo Uçağı (Air Freight)",
        "icon": "fa-plane",
        "equipment": "Kargo Uçağı (ULD Palet / Konteyner)",
        "equipment_note": "IATA Kuralı: 1 m³ = 167 kg hacimsel ağırlık kıyası.",
        "from_node": f"{dep_air['name']}",
        "to_node": f"{entry_air['name']} ({dest['country']})",
        "from_coord": [dep_air["lat"], dep_air["lng"]],
        "to_coord": [entry_air["lat"], entry_air["lng"]],
        "distance_km": air_direct_km,
        "duration_hours": flight_hours,
        "cost_tl": round(air_direct_km * cw_air["chargeable_weight_ton"] * COST_FACTORS["air"] + 5000, 2),
        "co2_kg": round((air_direct_km * cw_air["chargeable_weight_ton"] * EMISSION_FACTORS["air_cargo"]) / 1000.0, 1),
        "chargeable_weight": cw_air
    }

    leg3_air = {
        "leg_number": 3,
        "name": "Son Taşıma (Havalimanı -> Teslimat Adresi)",
        "mode": "Yerel Kamyonet Dağıtımı",
        "icon": "fa-truck",
        "equipment": "Şehir İçi Dağıtım Kamyoneti",
        "equipment_note": "Gümrük sonrası kapıya teslimat.",
        "from_node": f"{entry_air['name']}",
        "to_node": f"{dest['name']} Nihai Teslimat",
        "from_coord": [entry_air["lat"], entry_air["lng"]],
        "to_coord": [dest["lat"], dest["lng"]],
        "distance_km": on_road_km,
        "duration_hours": round(on_road_km / 45.0 + 1.0, 1),
        "cost_tl": round(on_road_km * cw_on["chargeable_weight_ton"] * COST_FACTORS["road"] + 800, 2),
        "co2_kg": round((on_road_km * cw_on["chargeable_weight_ton"] * EMISSION_FACTORS["road_truck"]) / 1000.0, 1),
        "chargeable_weight": cw_on
    }

    total_air_dist = round(leg1_air["distance_km"] + leg2_air["distance_km"] + leg3_air["distance_km"], 1)
    total_air_hours = round(leg1_air["duration_hours"] + leg2_air["duration_hours"] + leg3_air["duration_hours"] + 8.0, 1)  # 8 sa gümrük
    total_air_cost = round(leg1_air["cost_tl"] + leg2_air["cost_tl"] + leg3_air["cost_tl"], 2)
    total_air_co2 = round(leg1_air["co2_kg"] + leg2_air["co2_kg"] + leg3_air["co2_kg"], 1)

    air_chain = {
        "corridor_id": "chain_air_multimodal",
        "name": "3 Bacaklı Havayolu Zinciri (Ön Taşıma + Kargo Uçağı + Son Taşıma)",
        "legs": [leg1_air, leg2_air, leg3_air],
        "total_distance_km": total_air_dist,
        "total_transit_hours": total_air_hours,
        "total_cost_tl": total_air_cost,
        "total_co2_kg": total_air_co2,
        "eco_score": "D",
        "badge_color": "#ef4444",
        "description": "Zaman duyarlı veya ultra değerli yükler için en hızlı çözüm."
    }

    # Karayolu Reddi Bilgisi
    road_status = {
        "allowed": not is_overseas,
        "rejection_message": f"❌ Kesintisiz Karayolu Bağlantısı Yok! {origin['name']} ile {dest['name']} arasında kesintisiz otoyol/karayolu koridoru bulunmamaktadır (Okyanus / Kıtalararası Geçiş). Bu rota için yalnızca 3 Bacaklı Multimodal (Denizyolu veya Havayolu) kullanılabilir." if is_overseas else "Karayolu mümkündür ancak yüksek maliyetli ve yüksek karbonludur."
    }

    # Yeşil Lojistik Tasarruf Karşılaştırması
    co2_saved = round(air_chain["total_co2_kg"] - sea_chain["total_co2_kg"], 1)
    trees_equivalent = round(co2_saved / 22.0, 1)

    return {
        "success": True,
        "destination": dest,
        "origin": origin,
        "road_status": road_status,
        "chains": {
            "sea_multimodal": sea_chain,
            "air_multimodal": air_chain
        },
        "chargeable_weight_summary": {
            "road": cw_pre,
            "sea": cw_sea,
            "air": cw_air
        },
        "sustainability": {
            "recommended": "sea_multimodal",
            "co2_saved_kg": co2_saved,
            "trees_equivalent": trees_equivalent,
            "message": f"Havayolu yerine 3 Bacaklı Multimodal Denizyolu Konteyner zinciri tercih edilerek {co2_saved:,.0f} kg CO2 tasarrufu sağlandı ({trees_equivalent:,.0f} çam ağacının yıllık karbon emilimine eşdeğer)."
        }
    }
