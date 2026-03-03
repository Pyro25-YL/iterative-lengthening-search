import matplotlib.pyplot as plt
import networkx as nx
import math

# 1. DATA KOORDINAT & RUTE
coords = {
    'Pacet': (-7.6334, 112.5485), 'Mojosari': (-7.5022, 112.5454),
    'Prambon': (-7.4404, 112.5728), 'Krian': (-7.3914, 112.6027),
    'Waru': (-7.3481, 112.7215),
    'Gayungan': (-7.3146, 112.7269), 'Ngoro': (-7.5543, 112.6238),
    'Gempol': (-7.5653, 112.6788), 'Porong': (-7.5269, 112.6848),
    'Tanggulangin': (-7.5000, 112.6929), 'Candi': (-7.4620, 112.6879),
    'Buduran': (-7.4272, 112.6957), 'Gedangan': (-7.3941, 112.7210)
}

# Jarak antar simpul (Asumsi biaya dalam km)
adj = {
    'Pacet': {'Mojosari': 14.6},
    'Mojosari': {'Prambon': 7.5, 'Ngoro': 8.8},
    'Prambon': {'Krian': 7.2},
    'Krian': {'Waru': 8.0},
    'Ngoro': {'Gempol': 6.2},
    'Gempol': {'Porong': 4.3},
    'Porong': {'Tanggulangin': 3.1},
    'Tanggulangin': {'Candi': 4.4},
    'Candi': {'Buduran': 4.1},
    'Buduran': {'Gedangan': 4.6},
    'Gedangan': {'Waru': 5.2},
    'Waru': {'Gayungan': 4.5}
}

# 2. LOGIKA ALGORITMA ILS
def dls(node, goal, current_cost, threshold, path):
    if current_cost > threshold:
        return None, current_cost
    if node == goal:
        return path, current_cost
    
    min_over = float('inf')
    for neighbor, cost in adj.get(node, {}).items():
        res, next_t = dls(neighbor, goal, current_cost + cost, threshold, path + [neighbor])
        if res: return res, next_t
        if next_t < min_over: min_over = next_t
            
    return None, min_over

def run_ils(start, goal, init_t):
    t = init_t
    while True:
        print(f"Mencoba batas: {t} km...")
        path, final_cost = dls(start, goal, 0, t, [start])
        if path:
            return path, final_cost
        t = final_cost

# 3. VISUALISASI HASIL
def draw_results(final_path):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

    # --- GRAF JALUR ---
    G = nx.DiGraph()
    for u, neighbors in adj.items():
        for v, w in neighbors.items():
            G.add_edge(u, v, weight=w)

    pos_map = {n: (c[1], c[0]) for n, c in coords.items()}
    path_edges = list(zip(final_path, final_path[1:]))
    
    nx.draw(G, pos_map, ax=ax1, with_labels=True, node_size=500, node_color='lightgrey', font_size=8)
    nx.draw_networkx_edges(G, pos_map, edgelist=path_edges, ax=ax1, edge_color='green', width=3)
    ax1.set_title("Jalur Terpilih di Peta (Hijau)")

    # --- POHON PENCARIAN ---
    pos_tree = {
        'Pacet': (0, 10), 'Mojosari': (0, 9),
        'Prambon': (-1.5, 7), 'Krian': (-1.5, 5), 
        'Ngoro': (1.5, 8), 'Gempol': (1.5, 7), 'Porong': (1.5, 6), 
        'Tanggulangin': (1.5, 5), 'Candi': (1.5, 4), 'Buduran': (1.5, 3), 'Gedangan': (1.5, 2),
        'Waru': (0, 1), 'Gayungan': (0, 0)
    }
    nx.draw(G, pos_tree, ax=ax2, with_labels=True, node_size=500, node_color='skyblue', arrows=True)
    nx.draw_networkx_edges(G, pos_tree, edgelist=path_edges, ax=ax2, edge_color='green', width=3)
    ax2.set_title("Struktur Pohon & Jalur Solusi")

    plt.tight_layout()
    plt.show()

# MAIN
if __name__ == "__main__":
    path, cost = run_ils('Pacet', 'Gayungan', 20)
    print(f"\nJALUR DITEMUKAN: {' -> '.join(path)}")
    print(f"TOTAL JARAK: {cost} km")
    draw_results(path)