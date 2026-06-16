import os
import requests

API_KEY = os.environ.get("ORS_API_KEY", "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjA4NTg4YjJkOGU0MzRmZWE4ZGZmODQ0ZTdjODU5NGQwIiwiaCI6Im11cm11cjY0In0=")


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