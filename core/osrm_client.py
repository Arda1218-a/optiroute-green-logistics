"""
OSRM (Open Source Routing Machine) Entegrasyon Modülü
Gerçek karayolu mesafeleri, süreleri ve rota çizgilerini (GeoJSON) çeker.
İnternet bağlantısı olmadığında otomatik olarak Haversine (Kuş uçuşu) fallback moduna geçer.
"""

import math
import requests

OSRM_BASE_URL = "http://router.project-osrm.org"


def haversine_distance(coord1, coord2):
    """
    İki GPS koordinatı (lat, lon) arasındaki yeryüzü eğrisel mesafesini (metre) hesaplar.
    CS50 AI Hafta 0: A* Search için Admissible Heuristic (h(n)) olarak kullanılır.
    """
    lat1, lon1 = coord1
    lat2, lon2 = coord2
    R = 6371000  # Dünya yarıçapı (metre)

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (math.sin(delta_phi / 2.0) ** 2 +
         math.cos(phi1) * math.cos(phi2) * (math.sin(delta_lambda / 2.0) ** 2))
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def get_distance_matrix(coordinates):
    """
    Noktalar arası mesafe (metre) ve süre (saniye) matrisi üretir.
    coordinates: [[lat, lon], [lat, lon], ...]
    """
    n = len(coordinates)
    durations = [[0.0] * n for _ in range(n)]
    distances = [[0.0] * n for _ in range(n)]

    # OSRM lon,lat formatı bekler
    coord_str = ";".join([f"{lon},{lat}" for lat, lon in coordinates])
    url = f"{OSRM_BASE_URL}/table/v1/driving/{coord_str}?annotations=distance,duration"

    try:
        response = requests.get(url, timeout=4)
        if response.status_code == 200:
            data = response.json()
            if data.get("code") == "Ok":
                return {
                    "source": "osrm",
                    "distances": data.get("distances"),
                    "durations": data.get("durations")
                }
    except Exception:
        pass

    # Fallback: OSRM erişilemezse Haversine ile hesapla (Ortalama tır hızı: 60 km/h = 16.6 m/s)
    avg_speed_mps = 60000 / 3600  # ~16.67 m/s
    for i in range(n):
        for j in range(n):
            if i != j:
                dist = haversine_distance(coordinates[i], coordinates[j]) * 1.3  # %30 yol viraj payı
                distances[i][j] = dist
                durations[i][j] = dist / avg_speed_mps

    return {
        "source": "offline_haversine",
        "distances": distances,
        "durations": durations
    }


def get_route_geometry(ordered_coordinates):
    """
    Sıralanmış koordinat dizisini birleştiren gerçek yol poligonunu (GeoJSON) çeker.
    ordered_coordinates: [[lat, lon], ...]
    """
    if len(ordered_coordinates) < 2:
        return {"geometry": None, "distance": 0, "duration": 0, "source": "empty"}

    coord_str = ";".join([f"{lon},{lat}" for lat, lon in ordered_coordinates])
    url = f"{OSRM_BASE_URL}/route/v1/driving/{coord_str}?overview=full&geometries=geojson"

    try:
        response = requests.get(url, timeout=4)
        if response.status_code == 200:
            data = response.json()
            if data.get("code") == "Ok" and data.get("routes"):
                best_route = data["routes"][0]
                # OSRM koordinatları [lon, lat] döner -> Leaflet için [lat, lon] listesi de hazırlayabiliriz
                return {
                    "source": "osrm",
                    "distance_km": round(best_route["distance"] / 1000, 2),
                    "duration_min": round(best_route["duration"] / 60, 1),
                    "geojson": best_route["geometry"]  # [ [lon, lat], ... ]
                }
    except Exception:
        pass

    # Offline Fallback Geometri
    total_dist = 0
    total_duration = 0
    line_coords = []

    for i in range(len(ordered_coordinates)):
        lat, lon = ordered_coordinates[i]
        line_coords.append([lon, lat])  # GeoJSON standardı [lon, lat]
        if i > 0:
            d = haversine_distance(ordered_coordinates[i - 1], ordered_coordinates[i]) * 1.3
            total_dist += d
            total_duration += d / (60000 / 3600)

    return {
        "source": "offline_haversine",
        "distance_km": round(total_dist / 1000, 2),
        "duration_min": round(total_duration / 60, 1),
        "geojson": {
            "type": "LineString",
            "coordinates": line_coords
        }
    }
