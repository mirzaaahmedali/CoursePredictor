"""Stand-in for YOUR API, only so you can try the front end before connecting the real one.

    python tools/mock_api.py        listens on http://localhost:8000

POST /SearchEmployee   {"name": "Aditya"}      -> [ { "Basic Information": ..., "Tech Skills": ..., "Courses": ... } ]
POST /PredictCourses   ["SQL", "python"]       -> ["abc", "xyz", ...]
"""
from flask import Flask, jsonify, request

app = Flask(__name__)
app.json.sort_keys = False   # keep the key order exactly as written below

EMPLOYEES = [
   {
  "Basic Information": {
    "Name": "Aditya Verma",
    "Employee Id": 102,
    "Role": "Data Engineer",
    "Email": "aditya.verma@example.com",
    "Experience (years)": 4
  },
  "Tech Skills": [
    "SQL",
    "Python",
    "Airflow",
    "Kafka"
  ],
  "Courses": [
    "Intermediate SQL",
    "Event-Driven Systems with Kafka"
  ]
},
{
  "Basic Information": {
    "Name": "Priya Nair",
    "Employee Id": 103,
    "Role": "DevOps Engineer",
    "Email": "priya.nair@example.com",
    "Experience (years)": 8
  },
  "Tech Skills": [
    "Kubernetes",
    "Terraform",
    "AWS"
  ],
  "Courses": [
    
  ]
}
]

COURSES = {
    "sql": ["SQL Basics: Querying Relational Data", "Intermediate SQL and Query Optimization"],
    "python": ["Python Fundamentals for Developers", "Intermediate Python: OOP and Async"],
    "docker": ["Docker for Beginners", "Docker in Production"],
    "kubernetes": ["Kubernetes Essentials"],
}


@app.post("/SearchEmployee")
def search_employee():
    name = (request.get_json(silent=True) or {}).get("name", "").lower()
    return jsonify([e for e in EMPLOYEES if name in e["Basic Information"]["Name"].lower()])


@app.post("/PredictCourses")
def predict_courses():
    skills = request.get_json(silent=True) or []
    out = []
    for s in skills:
        for c in COURSES.get(str(s).lower(), []):
            if c not in out:
                out.append(c)
    return jsonify(out)


if __name__ == "__main__":
    app.run(port=8000)
