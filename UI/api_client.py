"""The only place that talks to your API. Change the HTTP details here if your API differs."""
import requests

import config


class ApiError(Exception):
    """Something went wrong calling the API. The message is safe to show to the user."""


def _request(method: str, endpoint: str, *, payload=None, params=None):
    url = f"{config.API_BASE_URL.rstrip('/')}/{endpoint.lstrip('/')}"
    headers = {}
    if config.API_KEY:
        headers[config.API_KEY_HEADER] = config.API_KEY
    try:
        resp = requests.request(
            method,
            url,
            json=payload,
            params=params,
            headers=headers,
            timeout=config.API_TIMEOUT,
        )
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


def _get(endpoint: str, params):
    return _request("GET", endpoint, params=params)


def _post(endpoint: str, payload):
    return _request("POST", endpoint, payload=payload)


def search_employee(name: str):
    """GET /employees/search?name=Aditya -> list of employees."""
    return _get(config.SEARCH_ENDPOINT, {"name": name})


def predict_courses(skills: list[str]):
    """POST {"queries": ["SQL", "python"]} -> scored course matches."""
    return _post(config.PREDICT_ENDPOINT, {"queries": skills})
