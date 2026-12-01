"""
Faz 3 Entegrasyon Testi
Çok Modlu (Multimodal / Intermodal) Taşımacılık ve Yeşil Lojistik Karbon Analizi
"""

import json
from app import app

def test_multimodal_system():
    print("[TEST] Flask Test Client ile Faz 3 Çok Modlu & Yeşil Lojistik testi başlatılıyor...")
    client = app.test_client()

    # 1. Test: Multimodal Hubs Endpoint
    res_hubs = client.get("/api/multimodal-hubs")
    assert res_hubs.status_code == 200, f"Hata: {res_hubs.status_code}"
    hubs_data = res_hubs.get_json()
    assert hubs_data["success"] is True
    assert "ports" in hubs_data["hubs"]
    assert "rail_terminals" in hubs_data["hubs"]
    print(f" [OK] /api/multimodal-hubs başarılı. {len(hubs_data['hubs']['ports'])} liman, {len(hubs_data['hubs']['rail_terminals'])} demiryolu hub'ı geldi.")

    # 2. Test: Multimodal Karşılaştırma (Ankara OSTİM -> Mersin Uluslararası Limanı)
    payload = {
        "origin": {
            "name": "OSTİM Lojistik Merkezi (Ankara)",
            "lat": 39.9725,
            "lng": 32.7483
        },
        "destination": {
            "name": "Mersin Uluslararası Limanı (MIP)",
            "lat": 36.7997,
            "lng": 34.6415
        },
        "weight_kg": 24000,
        "volume_m3": 80
    }

    print("[TEST] /api/multimodal-compare çağrılıyor (Ankara OSTİM -> Mersin Limanı)...")
    res_comp = client.post("/api/multimodal-compare", data=json.dumps(payload), content_type="application/json")
    assert res_comp.status_code == 200, f"Hata: {res_comp.status_code} - {res_comp.data}"
    result = res_comp.get_json()
    assert result["success"] is True

    data = result["data"]
    modes = data["modes"]
    sust = data["sustainability_summary"]

    print("\n--- Çok Modlu Koridor Karşılaştırma Sonuçları ---")
    for m in modes:
        print(f"\n[{m['name']}] (Skor: {m['eco_score']})")
        print(f"  - Mesafe : {m['distance_km']} km | Transit Süre: {m['duration_hours']} saat")
        print(f"  - Maliyet: {m['cost_tl']:,.2f} TL")
        print(f"  - Karbon : {m['co2_kg']} kg CO2 (Tasarruf Oranı: %{m['co2_savings_pct']})")

    print(f"\n[SÜRDÜRÜLEBİLİRLİK RAPORU]")
    print(f"  - Tavsiye Edilen Yeşil Mod : {sust['recommended_mode']}")
    print(f"  - Tasarruf Edilen CO2       : {sust['co2_saved_kg']} kg")
    print(f"  - Yıllık Ağaç Eşdeğerliği   : {sust['trees_equivalent']} Adet Çam Ağacı")
    print(f"  - Mesaj                    : {sust['message']}")

    # Doğrulama: Demiryolu CO2 salınımı, doğrudan karayolundan belirgin şekilde az olmalıdır
    road_mode = next(m for m in modes if m["id"] == "road")
    rail_mode = next(m for m in modes if m["id"] == "intermodal_rail")
    assert rail_mode["co2_kg"] < road_mode["co2_kg"], "Demiryolu emisyonu karayolundan düşük olmalıdır!"

    print("\n[OK] Faz 3 Çok Modlu Taşımacılık ve Yeşil Lojistik Doğrulandı!")

if __name__ == "__main__":
    test_multimodal_system()
