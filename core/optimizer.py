"""
Rota Optimizasyon Motoru (Route Optimizer)
CS50 AI Hafta 0 (Search Algoritmaları & Heuristics) prensipleriyle tasarlanmıştır.

Kullanılan Yaklaşımlar:
1. Nearest Neighbor (Açgözlü / Greedy Search):
   - Başlangıç durumundan (Depo) başlayarak her adımda maliyeti g(n) en düşük
     henüz ziyaret edilmemiş düğüme gider.
2. 2-Opt Yerel İyileştirme (Local Search):
   - Rotadaki kesişen ve gereksiz uzayan döngüleri tersine çevirerek çözer.
3. Brute Force (Tüm Olasılıklar - n <= 9 için):
   - Küçük durak sayılarında küresel minimumu (Global Optimum) garanti eder.
"""

import itertools


def solve_tsp_nearest_neighbor(distance_matrix, roundtrip=True):
    """
    Greedy (Açgözlü) Arama ile hızlı rota oluşturur.
    Karmaşıklık: O(n^2)
    """
    n = len(distance_matrix)
    if n <= 1:
        return [0], 0

    unvisited = set(range(1, n))
    current = 0
    route = [current]
    total_cost = 0

    while unvisited:
        # En yakın komşuyu seç (min g(n))
        next_node = min(unvisited, key=lambda node: distance_matrix[current][node])
        total_cost += distance_matrix[current][next_node]
        current = next_node
        route.append(current)
        unvisited.remove(current)

    if roundtrip:
        total_cost += distance_matrix[current][0]
        route.append(0)

    return route, total_cost


def apply_2opt(route, distance_matrix, roundtrip=True):
    """
    2-Opt Yerel Arama (Local Search):
    Rotadaki iki kenarı çaprazlayıp ters çevirerek daha kısa mesafe elde edilip edilemeyeceğini kontrol eder.
    Kesişen yolları çözer.
    """
    best_route = list(route)
    improved = True
    n = len(best_route)

    def route_distance(r):
        dist = 0
        for idx in range(len(r) - 1):
            dist += distance_matrix[r[idx]][r[idx + 1]]
        return dist

    best_distance = route_distance(best_route)

    # Maksimum 100 iterasyonla sınırla
    iterations = 0
    while improved and iterations < 100:
        improved = False
        iterations += 1
        # Başlangıç ve bitiş noktalarını (depo) sabit tut
        max_idx = n - 1 if roundtrip else n
        for i in range(1, max_idx - 1):
            for k in range(i + 1, max_idx):
                new_route = best_route[:i] + best_route[i:k + 1][::-1] + best_route[k + 1:]
                new_distance = route_distance(new_route)
                if new_distance < best_distance - 1e-4:
                    best_route = new_route
                    best_distance = new_distance
                    improved = True
                    break
            if improved:
                break

    return best_route, best_distance


def solve_tsp_exact(distance_matrix, roundtrip=True):
    """
    Tam Çözüm (Permütasyon / Brute Force):
    Nokta sayısı 9 veya daha az ise tüm permütasyonları deneyip mutlak en iyi rotayı bulur.
    """
    n = len(distance_matrix)
    if n <= 2:
        return solve_tsp_nearest_neighbor(distance_matrix, roundtrip)

    stops = list(range(1, n))
    best_route = None
    best_cost = float("inf")

    for perm in itertools.permutations(stops):
        curr_route = [0] + list(perm)
        if roundtrip:
            curr_route.append(0)

        cost = 0
        for i in range(len(curr_route) - 1):
            cost += distance_matrix[curr_route[i]][curr_route[i + 1]]

        if cost < best_cost:
            best_cost = cost
            best_route = curr_route

    return best_route, best_cost


def optimize_route(distance_matrix, roundtrip=True):
    """
    Optimizasyon orkestratörü:
    - 9 ve altı nokta için kesin çözüm (Exact Search)
    - 10+ nokta için Nearest Neighbor + 2-Opt Local Search
    """
    n = len(distance_matrix)
    if n <= 1:
        return [0], 0, "Tek Nokta"

    if n <= 9:
        best_route, best_cost = solve_tsp_exact(distance_matrix, roundtrip=roundtrip)
        method = f"Exact Search (Brute Force Permütasyon - {len(best_route)} nokta)"
    else:
        initial_route, initial_cost = solve_tsp_nearest_neighbor(distance_matrix, roundtrip=roundtrip)
        best_route, best_cost = apply_2opt(initial_route, distance_matrix, roundtrip=roundtrip)
        method = "Heuristic (Nearest Neighbor + 2-Opt Local Search)"

    return best_route, best_cost, method
