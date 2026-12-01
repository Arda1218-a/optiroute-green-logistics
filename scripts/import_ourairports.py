# -*- coding: utf-8 -*-
"""
davidmegginson/ourairports-data reposundan indirilen `airports.csv` dosyasını
OptiRoute'un kullandığı `data/world_airports.json` formatına dönüştürür.

Kullanım:
1. https://github.com/davidmegginson/ourairports-data adresinden `airports.csv`
   dosyasını indirip `data/airports.csv` konumuna kaydedin.
2. Komutu çalıştırın:
   python scripts/import_ourairports.py
"""

import csv
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "data", "airports.csv")
JSON_PATH = os.path.join(BASE_DIR, "data", "world_airports.json")


def import_airports_csv(csv_path: str = CSV_PATH, include_medium: bool = False) -> list[dict]:
    allowed_types = {"large_airport"}
    if include_medium:
        allowed_types.add("medium_airport")

    results = []
    with open(csv_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ap_type = (row.get("type") or "").strip()
            if ap_type not in allowed_types:
                continue

            iata = (row.get("iata_code") or "").strip()
            icao = (row.get("ident") or "").strip()
            if not iata and ap_type != "large_airport":
                continue

            try:
                lat = round(float(row["latitude_deg"]), 4)
                lng = round(float(row["longitude_deg"]), 4)
            except (TypeError, ValueError):
                continue

            name = (row.get("name") or "").strip()
            city = (row.get("municipality") or "").strip()
            iso_country = (row.get("iso_country") or "").strip()

            results.append({
                "id": f"apt_{(iata or icao).lower()}",
                "iata": iata or icao,
                "icao": icao,
                "name": name,
                "city": city or name,
                "country_code": iso_country,
                "country": iso_country,
                "lat": lat,
                "lng": lng,
                "type": "airport",
                "size": "L" if ap_type == "large_airport" else "M",
            })

    return results


def main():
    if not os.path.exists(CSV_PATH):
        print(f"Bilgi: '{CSV_PATH}' bulunamadı.")
        print("OurAirports verisini eklemek için:")
        print("1. https://github.com/davidmegginson/ourairports-data -> 'airports.csv' dosyasını indirin.")
        print(f"2. '{CSV_PATH}' yoluna kaydedin ve bu scripti tekrar çalıştırın.")
        return

    imported = import_airports_csv(CSV_PATH, include_medium=False)
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(imported, f, ensure_ascii=False, indent=2)

    print(f"Başarılı: {len(imported)} büyük uluslararası havalimanı '{JSON_PATH}' dosyasına aktarıldı.")


if __name__ == "__main__":
    main()
