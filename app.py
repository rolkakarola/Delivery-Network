import json
import os
import traceback
import time
import requests
from flask import Flask, jsonify, render_template, request

from algorithms.ors_matrix import build_distance_matrix_ors as build_distance_matrix
from algorithms.nearest_neighbor import nearest_neighbor
from algorithms.brute_force import brute_force
from algorithms.held_karp import held_karp
from algorithms.genetic import genetic
from algorithms.two_opt import two_opt

app = Flask(__name__)

API_KEY = os.environ.get("ORS_API_KEY", "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjA4NTg4YjJkOGU0MzRmZWE4ZGZmODQ0ZTdjODU5NGQwIiwiaCI6Im11cm11cjY0In0=")

DATASETS = {
    "small":  "data/locations_small.json",
    "medium": "data/locations_medium.json",
    "large":  "data/locations_large.json",
}

# In-process cache: dataset name → distance matrix
_matrix_cache = {}

# Disable brute force above this many stops (n! explodes)
BF_MAX_N  = 12
# Disable Held-Karp above this many stops (2^n explodes)
HK_MAX_N  = 22


def load_locations(dataset="small"):
    path = DATASETS.get(dataset, DATASETS["small"])
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_matrix(dataset, locations):
    if dataset not in _matrix_cache:
        _matrix_cache[dataset] = build_distance_matrix(locations)
    return _matrix_cache[dataset]


def safe_run(name, func, *args, **kwargs):
    try:
        start = time.time()
        result = func(*args, **kwargs)
        result["execution_time_s"] = round(time.time() - start, 6)
        result["status"] = "ok"
        return result
    except Exception as e:
        print(f"[ERROR] {name}: {e}")
        traceback.print_exc()
        return {
            "route_ids": [],
            "route_names": [],
            "coordinates": [],
            "total_distance_km": 0,
            "execution_time_s": 0,
            "status": "error",
            "error": str(e),
        }


def skipped(reason):
    return {
        "route_ids": [],
        "route_names": [],
        "coordinates": [],
        "total_distance_km": None,
        "execution_time_s": None,
        "status": "skipped",
        "reason": reason,
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/locations")
def api_locations():
    dataset = request.args.get("dataset", "small")
    return jsonify(load_locations(dataset))


ALGO_RUNNERS = {
    "nearest_neighbor": lambda locs, mat: safe_run("nearest_neighbor", nearest_neighbor, locs, mat, start_node=0, return_to_start=True),
    "brute_force":      lambda locs, mat: safe_run("brute_force",      brute_force,      locs, mat, start_node=0, return_to_start=True),
    "held_karp":        lambda locs, mat: safe_run("held_karp",        held_karp,        mat,  start_node=0, locations=locs),
    "genetic":          lambda locs, mat: safe_run("genetic",          genetic,          locs, mat, start_node=0),
    "two_opt":          lambda locs, mat: safe_run("two_opt",          two_opt,          locs, mat, start_node=0),
}


@app.route("/api/route/<algorithm>")
def api_route_single(algorithm):
    if algorithm not in ALGO_RUNNERS:
        return jsonify({"error": "unknown algorithm"}), 404

    dataset = request.args.get("dataset", "small")
    locations = load_locations(dataset)
    n = len(locations)
    matrix = get_matrix(dataset, locations)

    if algorithm == "brute_force" and n > BF_MAX_N:
        return jsonify({**skipped(f"Disabled for n>{BF_MAX_N} (n! permutations too slow)"), "bf_max_n": BF_MAX_N})
    if algorithm == "held_karp" and n > HK_MAX_N:
        return jsonify({**skipped(f"Disabled for n>{HK_MAX_N} (2ⁿ states too slow)"), "hk_max_n": HK_MAX_N})

    result = ALGO_RUNNERS[algorithm](locations, matrix)
    return jsonify({**result, "n": n, "bf_max_n": BF_MAX_N, "hk_max_n": HK_MAX_N})


@app.route("/api/geometry", methods=["POST"])
def geometry():
    data = request.get_json()
    route = data["route"]
    dataset = data.get("dataset", "small")
    locations = load_locations(dataset)

    coords_ordered = [[locations[i]["lng"], locations[i]["lat"]] for i in route]

    response = requests.post(
        "https://api.openrouteservice.org/v2/directions/driving-car/geojson",
        headers={"Authorization": API_KEY, "Content-Type": "application/json"},
        json={"coordinates": coords_ordered},
    )
    response.raise_for_status()

    feature = response.json()["features"][0]
    latlng = [[c[1], c[0]] for c in feature["geometry"]["coordinates"]]
    duration_s = feature["properties"]["summary"]["duration"]

    return jsonify({"coordinates": latlng, "duration_s": round(duration_s)})


def warm_cache():
    for ds in DATASETS:
        try:
            locs = load_locations(ds)
            get_matrix(ds, locs)
            print(f"[cache] matrix ready for '{ds}' ({len(locs)} stops)")
        except Exception as e:
            print(f"[cache] failed for '{ds}': {e}")


if __name__ == "__main__":
    warm_cache()
    app.run(debug=True, port=5001)
