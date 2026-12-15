"""Settings. Override any of them with environment variables, no code change needed."""
import os

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")   # where your API runs
SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT", "employees/search")
PREDICT_ENDPOINT = os.getenv("PREDICT_ENDPOINT", "courses/predict")

# Only if your API needs a key or token. The value is sent as-is, e.g. API_KEY="Bearer abc123".
API_KEY = os.getenv("API_KEY", "")
API_KEY_HEADER = os.getenv("API_KEY_HEADER", "Authorization")

API_TIMEOUT = float(os.getenv("API_TIMEOUT", "30"))   # seconds

# Which field of an employee holds the tech skills. Empty = detect it ("Tech Skills", "skills", ...).
# Set it if detection picks the wrong field, e.g. TECH_SKILLS_KEY="Technical Skills".
TECH_SKILLS_KEY = os.getenv("TECH_SKILLS_KEY", "")

