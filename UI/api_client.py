"""The only place that talks to your API. Change the HTTP details here if your API differs."""
import requests

import config


class ApiError(Exception):
    """Something went wrong calling the API. The message is safe to show to the user."""


def _post(endpoint: str, payload):
    url = f"{config.API_BASE_URL.rstrip('/')}/{endpoint.lstrip('/')}"
    headers = {}
    if config.API_KEY:
        headers[config.API_KEY_HEADER] = config.API_KEY
    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=config.API_TIMEOUT)
    except requests.ConnectionError:
        raise ApiError(f"Cannot reach the API at {url}. Is it running?")
    except requests.Timeout:
        raise ApiError(f"The API did not answer within {config.API_TIMEOUT:g} seconds.")
    except requests.RequestException as exc:
        raise ApiError(f"The API call failed ({exc.__class__.__name__}).")
    if resp.status_code >= 400:
        raise ApiError(f"The API returned an error ({resp.status_code}).")
    try:
        return resp.json()
    except ValueError:
        raise ApiError("The API answered, but not with valid JSON.")


def search_employee(name: str):
    """POST {"name": "Aditya"} -> list of employees."""
    return _post(config.SEARCH_ENDPOINT, {"name": name})


def predict_courses(skills: list[str]):
    """POST ["SQL", "python"] -> list of courses."""
    return _post(config.PREDICT_ENDPOINT, skills)
