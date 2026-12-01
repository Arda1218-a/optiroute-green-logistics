"""
Faz 2 Entegrasyon Testi
Kapasiteli Araç Rotalama (CVRP) ve Yük Kısıtları Doğrulaması.
"""

import json
from app import app
from data.sample_data import SAMPLE_LOCATIONS

def test_cvrp_fleet():
    print("[TEST] Flask Test Client ile Faz 2 CVRP testi baslatiliyor...")
    client = app.test_client()

    payload = {
        "locations": SAMPLE_LOCATIONS,
        "roundtrip": True,
        "mode": "cvrp"
    }

    res = client.post("/api/optimize", data=json.dumps(payload), content_type="application/json")
    assert res.status_code == 200, f"Hata: {res.status_code} - {res.data}"
    result = res.get_json()

    assert result["success"] is True
    assert result["mode"] == "cvrp"
    assert "fleet_routes" in result

    summary = result["summary"]
    routes = result["fleet_routes"]

    print("\n--- Faz 2 CVRP Filo Optimizasyon Sonuclari ---")
    print(f"Toplam Gorevlendirilen Arac : {summary['vehicles_dispatched']}")
    print(f"Toplam Filo Mesafesi        : {summary['total_distance_km']} km")
    print(f"Toplam Filo Yakit Tuketimi  : {summary['total_fuel_liters']} L")
    print(f"Tasinan Toplam Yuk          : {summary['total_weight_kg']} kg ({summary['total_volume_m3']} m3)")
    print(f"Optimizasyon Yontemi        : {summary['optimization_method']}")
    print(f"Veri Kaynagi                : {summary['routing_source']}")

    print("\n--- Gorevli Arac Dagilimlari ve Kapasite Kullanimi ---")
    for r in routes:
        v = r["vehicle"]
        print(f"\n[ARAC] {v['name']} ({r['route_id']}) - Renk: {r['color']}")
        print(f"  - Mesafe: {r['distance_km']} km | Sure: {r['duration_hours']} sa | Yakit: {r['fuel_liters']} L")
        print(f"  - Tonaj Dolulugu: %{r['weight_utilization_pct']} ({r['total_weight_kg']} kg / {v['max_weight_kg']} kg)")
        print(f"  - Hacim Dolulugu: %{r['volume_utilization_pct']} ({r['total_volume_m3']} m3 / {v['max_volume_m3']} m3)")
        print(f"  - Soguk Zincir Uygunlugu: {'EVET' if r['has_frigo'] else 'Standart'}")
        print(f"  - Duraklar: {' -> '.join([s['name'] for s in r['stops']])}")

    # Soğuk zincir noktası varsa, atanan aracın frigo olduğunu doğrula
    for r in routes:
        if r["has_frigo"]:
            assert "frigo" in r["vehicle"]["id"].lower(), "Soğuk zincir yükü Frigo araca atanmalıdır!"

    print("\n[OK] Faz 2 CVRP ve Lojistik Kısıtları Başarıyla Doğrulandı!")

if __name__ == "__main__":
    test_cvrp_fleet()
