# Employee Courses (Flask front end)

One page. Search an employee by name; each result shows the employee's details and, underneath,
the **courses predicted from that employee's tech skills**.

It calls your existing API:

- `POST SearchEmployee` with `{"name": "Aditya"}` -> list of employees (basic info, tech skills, courses)
- `POST PredictCourses` with `["SQL", "python"]` -> list of courses (sent once per employee, with that employee's skills)

The browser talks only to this app. This app calls your API from the server, so you do not need to configure CORS.

## Run

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# point it at your API (default is http://localhost:8000)
$env:API_BASE_URL = "http://localhost:8000"

python app.py            # open http://127.0.0.1:5001
```

No API yet? Run the stand-in first (second terminal): `python tools/mock_api.py`

## How the prediction works

1. The search result is drawn immediately.
2. The app finds the employee's tech skills in the result (a field named like "Tech Skills", "Technical Skills" or
   "Skills"; "Soft Skills" is ignored). Each employee with tech skills gets a **Predict Course** button.
3. Clicking the button asks `/courses?skill=SQL&skill=Python` in the background. The server sends those skills to
   `PredictCourses` and displays the returned courses in that employee's card.

No course predictions run until a button is clicked. If the API is down, only that card's prediction area shows the
error.

## Settings (environment variables)

| Variable | Default | Meaning |
|---|---|---|
| `API_BASE_URL` | `http://localhost:8000` | where your API runs |
| `SEARCH_ENDPOINT` | `SearchEmployee` | path of the search endpoint |
| `PREDICT_ENDPOINT` | `PredictCourses` | path of the predict endpoint |
| `TECH_SKILLS_KEY` | empty (auto-detect) | exact name of the field holding tech skills, if detection picks the wrong one |
| `API_KEY`, `API_KEY_HEADER` | empty, `Authorization` | only if your API needs a key, e.g. `API_KEY="Bearer abc"` |
| `API_TIMEOUT` | `30` | seconds to wait for the API |
| `PORT` | `5001` | port of this app |

## If your API differs from the spec

- Different HTTP method, headers or URL shape: edit `api_client.py` (the only file that calls the API).
- Different JSON shape: usually nothing to change. `render.py` draws any shape: keys become labels, lists of values
  become chips, lists of objects become tables. A list wrapped as `{"data": [...]}` is also accepted.
- Skills not found for an employee: set `TECH_SKILLS_KEY` to the exact field name.

## Files

- `app.py`              the search page and the `/courses` fragment
- `api_client.py`       the two API calls and their error handling
- `render.py`           turns the JSON into something the templates can draw; finds the tech skills
- `config.py`           settings
- `templates/`          `base.html`, `search.html`, `_courses.html` (prediction fragment), `_node.html`
- `static/`             `style.css`, `predict.js`
- `tools/mock_api.py`   stand-in API for trying the front end
