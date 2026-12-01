"""
Faz 1 Entegrasyon Testi
API ve Optimizasyon Motorunun Doğru Çalıştığını Doğrular.
"""

import json
from app import app
from data.sample_data import SAMPLE_LOCATIONS

def test_optimization():
    print("[TEST] Flask Test Client başlatılıyor...")
    client = app.test_client()

    # 1. Test: Sample Data Endpoint
    res = client.get("/api/sample-data")
    assert res.status_code == 200, f"Hata: {res.status_code}"
    data = res.get_json()
    assert data["success"] is True
    print(f" [OK] /api/sample-data basarili. {len(data['locations'])} ornek lokasyon geldi.")

    # 2. Test: Optimizasyon Endpoint
    payload = {
        "locations": SAMPLE_LOCATIONS,
        "roundtrip": True,
        "vehicle_id": "truck_standard"
    }

    print("[TEST] /api/optimize cagriliyor...")
    res = client.post("/api/optimize", data=json.dumps(payload), content_type="application/json")
    assert res.status_code == 200, f"Hata: {res.status_code} - {res.data}"
    result = res.get_json()
    assert result["success"] is True

    summary = result["summary"]
    print("\n--- Optimizasyon Test Sonuclari ---")
    print(f"Secilen Arac     : {summary['vehicle_name']}")
    print(f"Toplam Mesafe    : {summary['total_distance_km']} km")
    print(f"Tahmini Sure     : {summary['total_duration_hours']} saat ({summary['total_duration_min']} dk)")
    print(f"Yakıt Tuketimi   : {summary['estimated_fuel_liters']} L")
    print(f"Toplam Yuk       : {summary['total_weight_kg']} kg")
    print(f"Kullanilan Yontem: {summary['optimization_method']}")
    print(f"Veri Kaynagi     : {summary['routing_source']}")
    print(f"Durak Siralamasi : {len(result['ordered_locations'])} durak")

    print("\n[OK] Faz 1 Rota Optimizasyonu basariyla dogrulandi!")

if __name__ == "__main__":
    test_optimization()
