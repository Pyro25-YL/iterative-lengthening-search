import folium
import webbrowser
import os
import math

# 1. DATA KOORDINAT (Latitude, Longitude)
coords = {
    'Pacet': (-7.633433, 112.548584), 'Mojosari': (-7.502223, 112.545475),
    'Prambon': (-7.440412, 112.572808), 'Krian': (-7.391436, 112.602747),
    'Waru': (-7.348127, 112.721500),
    'Gayungan': (-7.314660, 112.726965), 'Ngoro': (-7.554373, 112.623888),
    'Gempol': (-7.565308, 112.678883), 'Porong': (-7.526907, 112.684811),
    'Tanggulangin': (-7.500042, 112.692966), 'Candi': (-7.462066, 112.687979),
    'Buduran': (-7.427276, 112.695738), 'Gedangan': (-7.394120, 112.721052)
}

# 2. DEFINISI ADJACENCY (Hubungan antar simpul)
# Kita akan hitung jarak (biaya) antar titik menggunakan rumus Haversine
def calculate_distance(c1, c2):
    lat1, lon1 = c1
    lat2, lon2 = c2
    radius = 6371 # km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return round(radius * c, 2)

# Membangun struktur Graph dengan biaya nyata
adj = {
    'Pacet': {'Mojosari': calculate_distance(coords['Pacet'], coords['Mojosari'])},
    'Mojosari': {
        'Prambon': calculate_distance(coords['Mojosari'], coords['Prambon']),
        'Ngoro': calculate_distance(coords['Mojosari'], coords['Ngoro'])
    },
    # Rute 1 (Barat)
    'Prambon': {'Krian': calculate_distance(coords['Prambon'], coords['Krian'])},
    'Krian': {'Waru': calculate_distance(coords['Krian'], coords['Waru'])},
    # Rute 2 (Timur)
    'Ngoro': {'Gempol': calculate_distance(coords['Ngoro'], coords['Gempol'])},
    'Gempol': {'Porong': calculate_distance(coords['Gempol'], coords['Porong'])},
    'Porong': {'Tanggulangin': calculate_distance(coords['Porong'], coords['Tanggulangin'])},
    'Tanggulangin': {'Candi': calculate_distance(coords['Tanggulangin'], coords['Candi'])},
    'Candi': {'Buduran': calculate_distance(coords['Candi'], coords['Buduran'])},
    'Buduran': {'Gedangan': calculate_distance(coords['Buduran'], coords['Gedangan'])},
    'Gedangan': {'Waru': calculate_distance(coords['Gedangan'], coords['Waru'])},
    # Final
    'Waru': {'Gayungan': calculate_distance(coords['Waru'], coords['Gayungan'])}
}

# 3. ALGORITMA ITERATIVE LENGTHENING SEARCH (ILS)
def depth_limited_search(node, goal, current_cost, threshold, path):
    if current_cost > threshold:
        return None, current_cost
    if node == goal:
        return path, current_cost
    
    min_over = float('inf')
    for neighbor, cost in adj.get(node, {}).items():
        if neighbor not in path:
            res, next_t = depth_limited_search(neighbor, goal, current_cost + cost, threshold, path + [neighbor])
            if res: return res, next_t
            if next_t < min_over: min_over = next_t
            
    return None, min_over

def run_ils(start, goal, initial_threshold):
    threshold = initial_threshold
    iteration = 1
    while True:
        print(f"Iterasi {iteration}: Mencoba threshold {threshold} km...")
        result, next_threshold = depth_limited_search(start, goal, 0, threshold, [start])
        
        if result:
            print(f"--- SOLUSI DITEMUKAN PADA {threshold} KM ---")
            return result, threshold
        
        if next_threshold == float('inf'):
            print("Tidak ada jalur yang ditemukan.")
            return None, None
        
        threshold = next_threshold
        iteration += 1

# 4. VISUALISASI PETA INTERAKTIF
def create_map(final_path):
    # Buat peta dasar
    m = folium.Map(location=[-7.45, 112.65], zoom_start=11, tiles='OpenStreetMap')

    # Tambahkan Marker untuk setiap kota
    for name, point in coords.items():
        color = 'red' if name == 'Pacet' else ('green' if name == 'Gayungan' else 'blue')
        folium.Marker(
            location=point,
            popup=f"{name}",
            icon=folium.Icon(color=color, icon='info-sign')
        ).add_to(m)

    # Tambahkan Jalur yang ditemukan ILS (Garis Biru)
    path_coords = [coords[node] for node in final_path]
    folium.PolyLine(
        path_coords, 
        color="blue", 
        weight=6, 
        opacity=0.8,
        tooltip="Hasil Jalur Optimal ILS"
    ).add_to(m)

    # Simpan dan Buka Otomatis
    file_name = "peta_ils_jatim.html"
    m.save(file_name)
    
    full_path = "file://" + os.path.realpath(file_name)
    print(f"\nMenampilkan peta di browser: {file_name}")
    webbrowser.open(full_path)

# --- EKSEKUSI UTAMA ---
if __name__ == "__main__":
    start_node = 'Pacet'
    goal_node = 'Gayungan'
    
    # Jalankan ILS
    best_path, total_dist = run_ils(start_node, goal_node, 10)
    
    if best_path:
        print(f"Jalur: {' -> '.join(best_path)}")
        print(f"Total Jarak: {total_dist} km")
        create_map(best_path)