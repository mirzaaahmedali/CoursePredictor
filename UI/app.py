"""Flask front end for the employee / course prediction API.

    python app.py        then open http://127.0.0.1:5001

One page: search an employee by name. Each result shows the employee's details and, underneath,
the courses predicted from that employee's tech skills (loaded in the background).
"""
import os

from flask import Flask, render_template, request

import api_client
import config
import render

app = Flask(__name__)


@app.get("/")
def search():
    name = request.args.get("name", "").strip()[:100]
    employees, error = None, None
    if "name" in request.args:
        if not name:
            error = "Type a name to search."
        else:
            try:
                data = api_client.search_employee(name)
                employees = [render.employee_view(e, i) for i, e in enumerate(render.as_list(data), 1)]
            except api_client.ApiError as exc:
                error = str(exc)
    return render_template("search.html", name=name, employees=employees, error=error)


@app.get("/courses")
def courses():
    """HTML fragment with the predicted courses for ?skill=SQL&skill=python (called by static/predict.js)."""
    skills = render.clean_skills(request.args.getlist("skill"))
    if not skills:
        return render_template("_courses.html", error="No tech skills to predict from."), 400
    try:
        data = api_client.predict_courses(skills)
    except api_client.ApiError as exc:
        return render_template("_courses.html", error=str(exc)), 502
    return render_template("_courses.html", courses=[render.to_node(c) for c in render.as_list(data)])


if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "5001")),
        debug=os.getenv("FLASK_DEBUG") == "1",
    )
