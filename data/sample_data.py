"""
Örnek Lojistik Veri Seti (Ankara & Sanayi / Lojistik Merkezleri)
OSTİM Teknik Üniversitesi ve Ankara sanayi/lojistik ekosistemine özel hazırlanmıştır.
"""

SAMPLE_LOCATIONS = [
    {
        "id": "depot",
        "name": "Merkez Depo (OSTİM Lojistik Merkezi)",
        "lat": 39.9725,
        "lng": 32.7483,
        "type": "depot",
        "cargo": None
    },
    {
        "id": "loc_1",
        "name": "İvedik OSB (Otomotiv Yan Sanayi)",
        "lat": 39.9912,
        "lng": 32.7567,
        "type": "delivery",
        "cargo": {
            "type": "Kuru Yük (Paletli)",
            "weight_kg": 3500,
            "volume_m3": 12,
            "priority": "Normal"
        }
    },
    {
        "id": "loc_2",
        "name": "Ankara Lojistik Üssü (Kazan ALÜ)",
        "lat": 40.0886,
        "lng": 32.5833,
        "type": "delivery",
        "cargo": {
            "type": "Konteyner / Genel Yük",
            "weight_kg": 8200,
            "volume_m3": 28,
            "priority": "Yüksek"
        }
    },
    {
        "id": "loc_3",
        "name": "Sincan 1. OSB (Ağır Makine & İmalat)",
        "lat": 39.9481,
        "lng": 32.5619,
        "type": "delivery",
        "cargo": {
            "type": "Ağır Yük (Endüstriyel)",
            "weight_kg": 6400,
            "volume_m3": 15,
            "priority": "Normal"
        }
    },
    {
        "id": "loc_4",
        "name": "Esenboğa Kargo Terminali (Hava Kargo)",
        "lat": 40.1281,
        "lng": 32.9950,
        "type": "delivery",
        "cargo": {
            "type": "Hassas / Kırılgan Elektronik",
            "weight_kg": 1200,
            "volume_m3": 8,
            "priority": "Çok Yüksek (Zaman Pencereli)"
        }
    },
    {
        "id": "loc_5",
        "name": "Akyurt Soğuk Hava Depoları (Gıda)",
        "lat": 40.1342,
        "lng": 33.0811,
        "type": "delivery",
        "cargo": {
            "type": "Soğuk Zincir (Bozulabilir Gıda)",
            "weight_kg": 4000,
            "volume_m3": 14,
            "priority": "Kritik (Isı Kontrollü)"
        }
    }
]

# Desteklenen Araç ve Yük Tipleri (Faz 2 Hazırlığı)
VEHICLE_PROFILES = [
    {
        "id": "truck_standard",
        "name": "Standart Tır (13.60 Dorse / Tenteli)",
        "max_weight_kg": 24000,
        "max_volume_m3": 88,
        "avg_speed_kmh": 70,
        "fuel_consumption_per_100km": 30.0  # Litre
    },
    {
        "id": "truck_frigo",
        "name": "Frigorifik Tır (Soğuk Zincir)",
        "max_weight_kg": 22000,
        "max_volume_m3": 82,
        "avg_speed_kmh": 68,
        "fuel_consumption_per_100km": 34.0
    },
    {
        "id": "van_city",
        "name": "Şehir İçi Dağıtım Kamyoneti (3.5T)",
        "max_weight_kg": 3500,
        "max_volume_m3": 18,
        "avg_speed_kmh": 50,
        "fuel_consumption_per_100km": 12.0
    }
]
