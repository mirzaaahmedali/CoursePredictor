"""Local-only FastAPI employee-data endpoint.

Install dependencies with `pip install fastapi uvicorn "psycopg[binary]"`.
Set SUPABASE_DB_PASSWORD, then run:
    uvicorn api:app --host 127.0.0.1 --reload
"""
from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field

from FetchEmployeeData import (
    connect_to_database,
    get_course_completed,
    get_course_completed_for_employees,
    get_employee_skills,
    get_employee_skills_for_employees,
    get_employees,
    search_employees_by_name,
)


class BasicInformation(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: str | None = Field(alias="Name")
    employee_id: str = Field(alias="Employee Id")
    role: str | None = Field(alias="Role")
    email: str | None = Field(alias="Email")
    experience_years: int | None = Field(alias="Experience (years)")


class EmployeeProfile(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    basic_information: BasicInformation = Field(alias="Basic Information")
    tech_skills: list[str] = Field(alias="Tech Skills")
    courses: list[str] = Field(alias="Courses")


class CoursePredictionRequest(BaseModel):
    queries: list[str] = Field(min_length=1)


class CourseRecommendation(BaseModel):
    score: float
    title: str
    level: str


app = FastAPI(title="Employee and Course API")


def load_employee_profiles(name: str | None = None) -> list[EmployeeProfile]:
    try:
        connection = connect_to_database()
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error

    with connection:
        employees = (
            get_employees(connection)
            if name is None
            else search_employees_by_name(connection, name)
        )
        employee_ids = [employee["Employee ID"] for employee in employees]
        if name is None:
            employee_skills = get_employee_skills(connection)
            completed_courses = get_course_completed(connection)
        else:
            employee_skills = get_employee_skills_for_employees(
                connection,
                employee_ids,
            )
            completed_courses = get_course_completed_for_employees(
                connection,
                employee_ids,
            )
        return build_employee_profiles(
            employees,
            employee_skills,
            completed_courses,
        )


def build_employee_profiles(
    employees: list[dict],
    employee_skills: list[dict],
    completed_courses: list[dict],
) -> list[EmployeeProfile]:
    skills_by_employee: dict[str, list[str]] = {}
    for row in employee_skills:
        employee_id = row.get("Employee ID")
        skill = row.get("Skill")
        if employee_id is not None and skill:
            skills = skills_by_employee.setdefault(employee_id, [])
            if skill not in skills:
                skills.append(skill)

    courses_by_employee: dict[str, list[str]] = {}
    for row in completed_courses:
        employee_id = row.get("Employee ID")
        course = row.get("Course Title")
        if employee_id is not None and course:
            courses = courses_by_employee.setdefault(employee_id, [])
            if course not in courses:
                courses.append(course)

    profiles = []
    for employee in employees:
        employee_id = employee["Employee ID"]
        profiles.append(
            EmployeeProfile(
                basic_information=BasicInformation(
                    name=employee["Name"],
                    employee_id=employee_id,
                    role=employee["Current Role"],
                    email=employee["Email"],
                    experience_years=employee["Years of Experience"],
                ),
                tech_skills=skills_by_employee.get(employee_id, []),
                courses=courses_by_employee.get(employee_id, []),
            )
        )
    return profiles


@app.get("/employees", response_model=list[EmployeeProfile])
def list_employees() -> list[EmployeeProfile]:
    return load_employee_profiles()


@app.get("/employees/search", response_model=list[EmployeeProfile])
def search_employee_profiles(
    name: str = Query(
        min_length=1,
        description="Case-insensitive substring to find in the employee name.",
    ),
) -> list[EmployeeProfile]:
    name = name.strip()
    if not name:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Name must contain at least one non-whitespace character.",
        )
    return load_employee_profiles(name)


@app.post("/courses/predict", response_model=list[CourseRecommendation])
def predict_courses(request: CoursePredictionRequest) -> list[CourseRecommendation]:
    from Embeding import GetCoursePredictions

    return GetCoursePredictions(request.queries)
