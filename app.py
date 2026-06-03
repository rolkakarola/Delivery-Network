import json
from flask import Flask, jsonify, render_template

from algorithms.utils import build_distance_matrix
from algorithms.nearest_neighbor import nearest_neighbor
from algorithms.brute_force import brute_force

app = Flask(__name__)


def load_locations():
    with open("data/locations.json", "r", encoding="utf-8") as file:
        return json.load(file)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/locations")
def api_locations():
    locations = load_locations()
    return jsonify(locations)


@app.route("/api/routes")
def api_routes():
    locations = load_locations()
    matrix = build_distance_matrix(locations)

    nn_result = nearest_neighbor(locations, matrix, start_node=0, return_to_start=True)
    bf_result = brute_force(locations, matrix, start_node=0, return_to_start=True)

    return jsonify({
        "nearest_neighbor": nn_result,
        "brute_force": bf_result
    })


if __name__ == "__main__":
    app.run(debug=True)