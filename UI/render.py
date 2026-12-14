"""Turns whatever JSON your API returns into a simple structure the templates can draw.

You do not need to list field names: keys become labels, lists of values become chips,
lists of objects become tables, and nested objects become label/value blocks.
"""
import re

import config

WRAPPER_KEYS = ("data", "results", "result", "items", "employees", "courses", "predictions")
NAME_KEYS = ("name", "fullname", "employeename")


def humanize(key) -> str:
    """'techSkills', 'Tech_Skills' and 'Tech Skills' all become 'Tech skills'."""
    text = re.sub(r"[_\-]+", " ", str(key))
    text = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", text)
    text = " ".join(text.split())
    return text[:1].upper() + text[1:].lower()


def as_list(data) -> list:
    """Accept a list, a single object, or an object that wraps the list ({"data": [...]})."""
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in WRAPPER_KEYS:
            if isinstance(data.get(key), list):
                return data[key]
        return [data]
    return []


def to_node(value) -> dict:
    if value is None or value == "" or value == [] or value == {}:
        return {"type": "empty"}
    if isinstance(value, bool):
        return {"type": "scalar", "text": "Yes" if value else "No"}
    if isinstance(value, dict):
        return {"type": "kv", "items": [(humanize(k), to_node(v)) for k, v in value.items()]}
    if isinstance(value, list):
        if all(isinstance(x, dict) for x in value):
            cols: list = []
            for row in value:
                for k in row:
                    if k not in cols:
                        cols.append(k)
            return {"type": "table", "cols": [humanize(c) for c in cols],
                    "rows": [[to_node(row.get(c)) for c in cols] for row in value]}
        if not any(isinstance(x, (dict, list)) for x in value):
            return {"type": "chips", "items": [str(x) for x in value]}
        return {"type": "list", "items": [to_node(x) for x in value]}
    return {"type": "scalar", "text": str(value)}


def _norm(key) -> str:
    return re.sub(r"[^a-z0-9]", "", str(key).lower())


def _find_name(emp: dict):
    for k, v in emp.items():
        if _norm(k) in NAME_KEYS and isinstance(v, (str, int)) and str(v).strip():
            return str(v)
    for v in emp.values():                      # one level down, e.g. inside "Basic Information"
        if isinstance(v, dict):
            found = _find_name(v)
            if found:
                return found
    return None


MAX_SKILLS = 30
SKILL_NAME_KEYS = ("skill", "skillname", "technology", "tech", "name", "title")


def clean_skills(raw) -> list[str]:
    """Trim, drop blanks, de-duplicate (case-insensitive), keep order. 'SQL', ' sql ' -> ['SQL']."""
    seen, out = set(), []
    for item in raw:
        skill = str(item).strip()[:60]
        if skill and skill.lower() not in seen:
            seen.add(skill.lower())
            out.append(skill)
    return out[:MAX_SKILLS]


def _skills_from(value) -> list[str]:
    """Skill names from the shapes an API might use for tech skills."""
    if isinstance(value, str):
        return re.split(r"[,;]", value)
    if isinstance(value, list):
        out = []
        for item in value:
            if isinstance(item, (dict, list, str)):
                out += _skills_from(item) if not isinstance(item, str) else [item]
            elif not isinstance(item, bool) and item is not None:
                out.append(str(item))
        return out
    if isinstance(value, dict):
        for k, v in value.items():              # one skill object: {"Skill": "Python", "Level": "Advanced"}
            if _norm(k) in SKILL_NAME_KEYS and isinstance(v, (str, int)) and not isinstance(v, bool):
                return [str(v)]
        out = []
        for k, v in value.items():              # {"Python": "Advanced"} or {"Languages": ["C#", "SQL"]}
            out += _skills_from(v) if isinstance(v, (list, dict)) else [str(k)]
        return out
    return []


def extract_skills(emp: dict) -> list[str]:
    """The employee's tech skills, found by key name ('Tech Skills', 'technicalSkills', 'skills', ...)."""
    wanted = _norm(config.TECH_SKILLS_KEY) if config.TECH_SKILLS_KEY else None
    keys = [k for k in emp if _norm(k) != "" and "soft" not in _norm(k)]
    if wanted:
        pick = [k for k in keys if _norm(k) == wanted]
    else:
        pick = ([k for k in keys if _norm(k) in ("techskills", "technicalskills", "techskill")]
                or [k for k in keys if _norm(k) == "skills"]
                or [k for k in keys if "skill" in _norm(k)])
    return clean_skills(_skills_from(emp[pick[0]])) if pick else []


def employee_view(emp, index: int) -> dict:
    """One search result -> {"title", "sections": [{"title", "node"}], "skills": [tech skill names]}."""
    if not isinstance(emp, dict):
        return {"title": f"Employee {index}", "sections": [{"title": None, "node": to_node(emp)}], "skills": []}
    simple = {k: v for k, v in emp.items() if not isinstance(v, (dict, list))}
    sections = []
    if simple:
        sections.append({"title": "Details", "node": to_node(simple)})
    for k, v in emp.items():
        if k not in simple:
            sections.append({"title": humanize(k), "node": to_node(v)})
    return {"title": _find_name(emp) or f"Employee {index}", "sections": sections, "skills": extract_skills(emp)}
