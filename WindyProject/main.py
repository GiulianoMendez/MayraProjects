import requests

# Todas las estaciones del mapa (puedes ajustar las coordenadas si ella te pasa las oficiales)
STATIONS = {
    "E01": (12.002, -73.663),
    "E02": (11.864, -73.705),
    "E03": (11.839, -73.579),
    "E04": (11.738, -73.836),
    "E05": (11.688, -73.677),
    "E06": (11.681, -73.499),
    "E07": (11.596, -73.823),
    "E09": (11.532, -73.498),
}

TARGET = ["E04", "E05", "E07"]  # Cambia a list(STATIONS.keys()) para monitorear todas

lats = ",".join(str(STATIONS[s][0]) for s in TARGET)
lons = ",".join(str(STATIONS[s][1]) for s in TARGET)

# 1. Request de vientos (nudos)
wind_resp = requests.get(
    "https://api.open-meteo.com/v1/forecast",
    params={
        "latitude": lats,
        "longitude": lons,
        "hourly": "wind_speed_10m,wind_gusts_10m,wind_direction_10m",
        "wind_speed_unit": "kn",
        "cell_selection": "sea",
        "timezone": "America/Bogota",
        "forecast_days": 2,
    },
    timeout=15,
).json()

# 2. Request de oleaje (metros y segundos)
marine_resp = requests.get(
    "https://marine-api.open-meteo.com/v1/marine",
    params={
        "latitude": lats,
        "longitude": lons,
        "hourly": "wave_height,wave_period,wave_direction,swell_wave_height",
        "cell_selection": "sea",
        "timezone": "America/Bogota",
        "forecast_days": 2,
    },
    timeout=15,
).json()

# Si solo se pide 1 estación, Open-Meteo devuelve un dict en vez de una lista
wind_list = [wind_resp] if isinstance(wind_resp, dict) else wind_resp
marine_list = [marine_resp] if isinstance(marine_resp, dict) else marine_resp

for name, w, m in zip(TARGET, wind_list, marine_list):
    lat, lon = STATIONS[name]
    print(f"\n=== {name} ({lat}, {lon}) ===")
    print(f"{'Hora (COL)':<17} | {'Viento':<9} | {'Rachas':<9} | {'Dir°':<5} | {'Ola':<7} | {'Periodo':<8} | {'Swell':<7}")
    print("-" * 78)

    wh = w["hourly"]
    mh = m["hourly"]

    # Próximas 24h en pasos de 3 horas
    for i in range(0, 25, 3):
        t = wh["time"][i].replace("T", " ")
        ws = wh["wind_speed_10m"][i]
        wg = wh["wind_gusts_10m"][i]
        wd = wh["wind_direction_10m"][i]
        h_wave = mh["wave_height"][i]
        p_wave = mh["wave_period"][i]
        swell = mh["swell_wave_height"][i]

        print(
            f"{t:<17} | {ws:>5.1f} kt  | {wg:>5.1f} kt  | {wd:>4.0f}° | "
            f"{h_wave:>4.2f} m  | {p_wave:>5.1f} s  | {swell:>4.2f} m"
        )