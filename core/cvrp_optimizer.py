"""
Kapasiteli Araç Rotalama Motoru (CVRP - Capacitated Vehicle Routing Problem)
OSTİM Teknik Lojistik & CS50 AI Rotalama Mimarisi (Faz 2)

Özellikler:
1. Dorse ve Araç Kapasite Kontrolleri:
   - Tonaj Kısıtı (Azami Brüt Ağırlık kg)
   - Hacim Kısıtı (Metreküp m3)
2. Yük Tipi ve Araç Uyumluluğu:
   - Soğuk Zincir (Frigorifik dorse zorunluluğu)
   - Hassas / Kırılgan Yük (Özel taşıma kuralları)
   - Ağır Endüstriyel Yük (Tır zorunluluğu)
3. Algoritma:
   - Clarke-Wright Tasarruf Algoritması (Savings Heuristic)
   - CS50 AI 2-Opt Yerel Arama İyileştirmesi
"""

from core.optimizer import optimize_route


def check_continuous_road_connectivity(origin, stops):
    """
    Çıkış noktası (Depo) ile teslimat durakları arasında kesintisiz karayolu 
    bağlantısı (otoyol/köprü/tünel) olup olmadığını coğrafi kısıtlarla denetler.
    Kıtalararası veya okyanus aşırı hedeflerde tır/kamyon rotalamasını otomatik reddeder.
    """
    if not origin or not stops:
        return True, None, "Geçerli durak listesi"

    o_lat = origin.get("lat", 39.9725)
    o_lng = origin.get("lng", 32.7483)

    # Türkiye / Avrasya çıkışlı kabul edildiğinde okyanus ve ada bariyerleri
    overseas_keywords = [
        "boston", "new york", "los angeles", "chicago", "houston", "savannah", "vancouver", "montreal", "toronto", "abd", "usa", "amerika",
        "santos", "são paulo", "sao paulo", "buenos aires", "arjantin", "brezilya", "santiago", "şili", "lima", "peru", "kolombiya", "bogota",
        "melbourne", "sydney", "brisbane", "avustralya", "australia", "auckland", "yeni zelanda",
        "tokyo", "yokohama", "osaka", "kobe", "nagoya", "japonya", "japan",
        "durban", "cape town", "güney afrika", "lagos", "nijerya", "mombasa", "kenya"
    ]

    for stop in stops:
        s_lat = stop.get("lat", 0.0)
        s_lng = stop.get("lng", 0.0)
        s_name = stop.get("name", "").lower()

        # 1. İsim / Şehir Eşleşmesi Kontrolü
        for kw in overseas_keywords:
            if kw in s_name:
                return False, stop, (
                    f"❌ Kesintisiz Karayolu Bağlantısı Reddedildi: '{stop['name']}' denizaşırı bir bölgededir "
                    f"ve doğrudan karayolu/tır ile sevkiyat yapılamaz (Okyanus / Kıtalararası Geçiş). "
                    f"Lütfen '3 Bacaklı Küresel Multimodal Zincir' modunu kullanın."
                )

        # 2. Coğrafi Koordinat ve Kıta Sınırları Kontrolü
        # Amerika Kıtaları (Kuzey & Güney): Atlantik Okyanusu engeli (Boylam < -25°)
        if s_lng < -25.0:
            return False, stop, (
                f"❌ Kesintisiz Karayolu Bağlantısı Reddedildi: Belirlenen durak '{stop['name']}' (Boylam: {s_lng:.2f}°) "
                f"Amerika kıtasında yer almaktadır. Atlantik Okyanusu üzerinden kesintisiz karayolu bağlantısı yoktur! "
                f"Lütfen '3 Bacaklı Küresel Multimodal Zincir' sekmesini kullanın."
            )

        # Avustralya / Okyanusya: Hint ve Pasifik Okyanusu engeli (Enlem < 0° ve Boylam > 95°)
        if s_lat < 0.0 and s_lng > 95.0:
            return False, stop, (
                f"❌ Kesintisiz Karayolu Bağlantısı Reddedildi: Belirlenen durak '{stop['name']}' (Enlem: {s_lat:.2f}°, Boylam: {s_lng:.2f}°) "
                f"Okyanusya / Avustralya kıtasında yer almaktadır. Kesintisiz karayolu bağlantısı mevcut değildir! "
                f"Lütfen '3 Bacaklı Küresel Multimodal Zincir' sekmesini kullanın."
            )

        # Japonya / Ada Ülkeleri: Doğu Çin Denizi & Pasifik engeli (Boylam > 128° ve Enlem > 25° ve Enlem < 46°)
        if s_lng > 128.0 and 25.0 < s_lat < 46.0:
            return False, stop, (
                f"❌ Kesintisiz Karayolu Bağlantısı Reddedildi: '{stop['name']}' ada ülkesinde (Japonya / Doğu Asya) "
                f"yer almaktadır. Denizyolu Konteyner veya Havayolu aktarması zorunludur!"
            )

        # Sahra Altı / Güney Afrika: Kara lojistiği koridoru bulunmayan uzak kıta ucu (Enlem < -15°)
        if s_lat < -15.0 and s_lng < 55.0:
            return False, stop, (
                f"❌ Kesintisiz Karayolu Bağlantısı Reddedildi: '{stop['name']}' Güney Afrika bölgesindedir. "
                f"Kesintisiz karayolu koridoru bulunmamaktadır; denizyolu/havayolu zorunludur."
            )

    return True, None, "Tüm duraklar karayoluyla erişilebilir."


def check_cargo_vehicle_compatibility(cargo, vehicle):
    """
    Belirli bir yükün belirli bir araç profili tarafından taşınıp taşınamayacağını denetler.
    """
    if not cargo:
        return True, "Yük yok"

    cargo_type = cargo.get("type", "Genel Kuru Yük")
    weight = cargo.get("weight_kg", 0)
    volume = cargo.get("volume_m3", 0)

    # 1. Kapasite kontrolü (tek nokta tek başına aracı aşıyorsa)
    if weight > vehicle["max_weight_kg"]:
        return False, f"Ağırlık ({weight} kg), araç kapasitesini ({vehicle['max_weight_kg']} kg) aşıyor."

    if volume > vehicle["max_volume_m3"]:
        return False, f"Hacim ({volume} m³), araç hacmini ({vehicle['max_volume_m3']} m³) aşıyor."

    # 2. Soğuk zincir kontrolü: Sadece Frigorifik araçlar taşıyabilir
    if "Soğuk" in cargo_type or "Gıda" in cargo_type:
        if "frigo" not in vehicle["id"].lower():
            return False, "Soğuk Zincir yükleri yalnızca Frigorifik araçla taşınabilir."

    # 3. Ağır Sanayi / Konteyner yükü: Küçük kamyonet taşıyamaz
    if "Ağır" in cargo_type or "Konteyner" in cargo_type:
        if vehicle["id"] == "van_city":
            return False, "Ağır Sanayi / Konteyner yükleri kamyonetle taşınamaz, Tır gereklidir."

    return True, "Uyumlu"


def solve_cvrp_clarke_wright(locations, distance_matrix, available_vehicles, roundtrip=True):
    """
    Clarke-Wright Tasarruf Yöntemi ile Kapasiteli Araç Rotalama (CVRP) Çözücüsü.

    locations: [Depo, Durak1, Durak2, ...]
    distance_matrix: [n x n] mesafe matrisi
    available_vehicles: Kullanılabilir araç listesi [{ id, name, max_weight_kg, max_volume_m3, ... }]
    """
    n = len(locations)
    if n <= 1:
        return []

    # Depo her zaman index 0'dır
    deliveries = list(range(1, n))

    # Adım 1: Soğuk Zincir ve özel uyumluluk gereksinimlerine göre durakları filtrele
    # Frigo gerektirenleri ve standartları ayır
    frigo_stops = []
    general_stops = []

    for i in deliveries:
        cargo = locations[i].get("cargo") or {}
        cargo_type = cargo.get("type", "")
        if "Soğuk" in cargo_type or "Gıda" in cargo_type:
            frigo_stops.append(i)
        else:
            general_stops.append(i)

    # Adım 2: Tasarruf Matrisini Hesapla
    # S(i, j) = d(0, i) + d(0, j) - d(i, j)
    savings = []
    for i in range(1, n):
        for j in range(i + 1, n):
            # Soğuk zincir ile normal yük ayrı araç gerektirebileceğinden aynı rotada zorunlu olmadıkça birleştirmeyi kısıtla
            s_val = distance_matrix[0][i] + distance_matrix[0][j] - distance_matrix[i][j]
            savings.append((s_val, i, j))

    # Tasarrufları azalan sırada diz (en karlı birleştirmeler en başta)
    savings.sort(key=lambda x: x[0], reverse=True)

    # Adım 3: Başlangıçta her teslimat için tekil rota: [0, i, 0]
    routes = {i: [i] for i in deliveries}
    route_cargo = {}
    for i in deliveries:
        c = locations[i].get("cargo") or {}
        route_cargo[i] = {
            "weight_kg": c.get("weight_kg", 0),
            "volume_m3": c.get("volume_m3", 0),
            "has_frigo": ("Soğuk" in c.get("type", "") or "Gıda" in c.get("type", "")),
            "has_heavy": ("Ağır" in c.get("type", "") or "Konteyner" in c.get("type", ""))
        }

    # Adım 4: Rotaları tasarrufa göre birleştir
    for s_val, i, j in savings:
        # i ve j hangi rotalarda?
        route_i_id = None
        route_j_id = None
        for r_id, r_stops in routes.items():
            if i in r_stops:
                route_i_id = r_id
            if j in r_stops:
                route_j_id = r_id

        if route_i_id is None or route_j_id is None or route_i_id == route_j_id:
            continue

        r_i = routes[route_i_id]
        r_j = routes[route_j_id]

        # Birleştirme kuralı: i ve j uç noktalarda olmalıdır
        can_merge = False
        merge_order = []

        if r_i[-1] == i and r_j[0] == j:
            can_merge = True
            merge_order = r_i + r_j
        elif r_j[-1] == j and r_i[0] == i:
            can_merge = True
            merge_order = r_j + r_i
        elif r_i[0] == i and r_j[0] == j:
            can_merge = True
            merge_order = list(reversed(r_i)) + r_j
        elif r_i[-1] == i and r_j[-1] == j:
            can_merge = True
            merge_order = r_i + list(reversed(r_j))

        if not can_merge:
            continue

        # Kapasite kontrolü: Bu birleşik rotayı taşıyabilecek uygun bir araç var mı?
        combined_weight = route_cargo[route_i_id]["weight_kg"] + route_cargo[route_j_id]["weight_kg"]
        combined_volume = route_cargo[route_i_id]["volume_m3"] + route_cargo[route_j_id]["volume_m3"]
        combined_frigo = route_cargo[route_i_id]["has_frigo"] or route_cargo[route_j_id]["has_frigo"]
        combined_heavy = route_cargo[route_i_id]["has_heavy"] or route_cargo[route_j_id]["has_heavy"]

        # Filoda bunu taşıyacak araç var mı kontrolü
        feasible = False
        for v in available_vehicles:
            if combined_weight <= v["max_weight_kg"] and combined_volume <= v["max_volume_m3"]:
                if combined_frigo and "frigo" not in v["id"].lower():
                    continue
                if combined_heavy and v["id"] == "van_city":
                    continue
                feasible = True
                break

        if feasible:
            # Rotaları birleştir
            routes[route_i_id] = merge_order
            route_cargo[route_i_id] = {
                "weight_kg": combined_weight,
                "volume_m3": combined_volume,
                "has_frigo": combined_frigo,
                "has_heavy": combined_heavy
            }
            del routes[route_j_id]
            del route_cargo[route_j_id]

    # Adım 5: Elde edilen her rota için en uygun aracı ata ve rota içi sırayı 2-Opt ile mükemmelleştir
    assigned_routes = []
    used_vehicles = []
    route_colors = ["#3b82f6", "#10b981", "#f59e0b", "#8b5cf6", "#ec4899", "#06b6d4"]

    color_idx = 0
    for r_id, stops in routes.items():
        total_w = route_cargo[r_id]["weight_kg"]
        total_v = route_cargo[r_id]["volume_m3"]
        needs_frigo = route_cargo[r_id]["has_frigo"]
        needs_heavy = route_cargo[r_id]["has_heavy"]

        # En uygun (en az maliyetli/küçük ama yeterli) aracı seç
        best_vehicle = None
        for v in sorted(available_vehicles, key=lambda x: x["max_weight_kg"]):
            if total_w <= v["max_weight_kg"] and total_v <= v["max_volume_m3"]:
                if needs_frigo and "frigo" not in v["id"].lower():
                    continue
                if needs_heavy and v["id"] == "van_city":
                    continue
                best_vehicle = v
                break

        if not best_vehicle:
            # Eğer hiçbir araç yetmiyorsa en büyük tırı ver
            best_vehicle = max(available_vehicles, key=lambda x: x["max_weight_kg"])

        # Rota içi alt matrisi oluşturup CS50 AI optimizasyonu çalıştır
        sub_indices = [0] + stops
        sub_matrix = [[distance_matrix[i][j] for j in sub_indices] for i in sub_indices]

        opt_sub_order, opt_cost, method = optimize_route(sub_matrix, roundtrip=roundtrip)
        actual_order = [sub_indices[idx] for idx in opt_sub_order]

        # Kapasite doluluk oranları
        weight_utilization = round((total_w / best_vehicle["max_weight_kg"]) * 100, 1)
        volume_utilization = round((total_v / best_vehicle["max_volume_m3"]) * 100, 1)

        assigned_routes.append({
            "route_id": f"fleet_{color_idx + 1}",
            "vehicle": best_vehicle,
            "color": route_colors[color_idx % len(route_colors)],
            "stops_indices": actual_order,
            "total_weight_kg": total_w,
            "total_volume_m3": total_v,
            "weight_utilization_pct": weight_utilization,
            "volume_utilization_pct": volume_utilization,
            "has_frigo": needs_frigo,
            "has_heavy": needs_heavy,
            "sub_cost_meters": opt_cost
        })
        color_idx += 1

    return assigned_routes
