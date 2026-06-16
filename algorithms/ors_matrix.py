import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ.get("ORS_API_KEY")


def build_distance_matrix_ors(locations):
    coords = [[loc["lng"], loc["lat"]] for loc in locations]

    url = "https://api.openrouteservice.org/v2/matrix/driving-car"

    headers = {
        "Authorization": API_KEY,
        "Content-Type": "application/json"
    }

    body = {
        "locations": coords,
        "metrics": ["distance"]
    }

    response = requests.post(url, json=body, headers=headers)
    response.raise_for_status()

    data = response.json()["distances"]

    # convert meters → km
    return [[d / 1000 for d in row] for row in data]