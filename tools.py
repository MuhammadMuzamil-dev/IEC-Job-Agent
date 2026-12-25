"""The three tools our job-hunting agent can use.

A tool is a Python function plus a description the model can read.
The model asks the agent loop (see agent.py) to run these functions.
"""
import csv
import html
import re
from datetime import date, datetime, timezone
from pathlib import Path

import requests

FOLDER = Path("applications")  # drafts and the tracker are saved here
JOB_SEARCH_URL = "https://himalayas.app/jobs/api/search"
MAX_SEARCH_RESULTS = 6  # Keep the response small enough for free models.
MAX_DESCRIPTION_CHARS = 3000


def read_profile() -> str:
    """Who am I? Skills and experience from profile.md."""
    return Path("profile.md").read_text(encoding="utf-8")


def _as_text(value, default="Not specified") -> str:
    """Format API values safely without assuming that every field exists."""
    if value is None or value == "":
        return default
    if isinstance(value, (list, tuple, set)):
        cleaned = [str(item).strip() for item in value if item not in (None, "")]
        return ", ".join(cleaned) if cleaned else default
    return str(value)


def _format_location_restrictions(value) -> str:
    """Summarize long country lists while explicitly showing Pakistan eligibility."""
    if not value:
        return "Not specified"
    if not isinstance(value, (list, tuple, set)):
        return str(value)

    countries = [str(item).strip() for item in value if item not in (None, "")]
    if len(countries) <= 8:
        return ", ".join(countries) if countries else "Not specified"

    pakistan_included = any(country.casefold() == "pakistan" for country in countries)
    eligibility = "Pakistan included" if pakistan_included else "Pakistan not listed"
    return f"{len(countries)} countries; {eligibility}"


def _format_timezone_restrictions(value) -> str:
    """Summarize timezone restrictions and explicitly identify UTC+5 availability."""
    if not value:
        return "Not specified"
    if not isinstance(value, (list, tuple, set)):
        return str(value)

    offsets = []
    for item in value:
        try:
            offsets.append(float(item))
        except (TypeError, ValueError):
            continue

    if not offsets:
        return "Not specified"

    def display(offset):
        number = int(offset) if offset.is_integer() else offset
        sign = "+" if offset >= 0 else ""
        return f"UTC{sign}{number}"

    if len(offsets) <= 8:
        return ", ".join(display(offset) for offset in offsets)

    pakistan_timezone_included = any(abs(offset - 5) < 0.001 for offset in offsets)
    eligibility = "UTC+5 included" if pakistan_timezone_included else "UTC+5 not listed"
    return f"{len(offsets)} offsets; {eligibility}"


def _clean_html(value: str) -> str:
    """Convert a job description's HTML into readable plain text."""
    if not value:
        return ""
    value = re.sub(r"(?is)<(script|style)\b[^>]*>.*?</\1>", " ", value)
    value = re.sub(r"(?i)<\s*br\s*/?\s*>|</\s*(p|li|div|h[1-6]|section|tr)\s*>", "\n", value)
    value = re.sub(r"<[^>]+>", " ", value)
    value = html.unescape(value)
    value = re.sub(r"[ \t\xa0]+", " ", value)
    value = re.sub(r"\n\s*\n+", "\n", value)
    return value.strip()


def _format_timestamp(value) -> str:
    """Convert a Unix timestamp to a readable UTC date, if supplied."""
    if value in (None, ""):
        return "Not specified"
    try:
        return datetime.fromtimestamp(float(value), tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    except (TypeError, ValueError, OverflowError, OSError):
        return "Not specified"


def _format_salary(job: dict) -> str:
    """Format salary fields when the API provides them."""
    minimum = job.get("minSalary")
    maximum = job.get("maxSalary")
    if minimum is None and maximum is None:
        return "Not specified"

    currency = _as_text(job.get("currency"), "")
    period = _as_text(job.get("salaryPeriod"), "")
    if minimum is not None and maximum is not None:
        amount = f"{minimum}-{maximum}"
    elif minimum is not None:
        amount = f"from {minimum}"
    else:
        amount = f"up to {maximum}"

    return " ".join(part for part in (currency, amount, period) if part)


def search_jobs(keyword: str) -> str:
    """Find live remote jobs open to people in Pakistan, with requirements and matching metadata."""
    response = requests.get(
        JOB_SEARCH_URL,
        params={"q": keyword, "country": "PK"},
        timeout=30,
    )
    response.raise_for_status()

    payload = response.json() or {}
    all_jobs = payload.get("jobs") or []
    eligible_jobs = [
        job for job in all_jobs
        if isinstance(job, dict) and "18+" not in str(job.get("title") or "")
    ]

    if not eligible_jobs:
        return "No jobs found. Try a shorter or more general keyword."

    total_count = payload.get("totalCount")
    if total_count is None:
        total_count = len(eligible_jobs)

    selected_jobs = eligible_jobs[:MAX_SEARCH_RESULTS]
    lines = [
        (
            f"Jobs open to Pakistan, from himalayas.app. API reports "
            f"{total_count} matching jobs overall; showing {len(selected_jobs)} "
            f"of {len(eligible_jobs)} jobs returned on this page."
        ),
        (
            f"Only the first {MAX_SEARCH_RESULTS} results from this API page are "
            "provided to the agent; later pages have not been fetched."
        ),
    ]

    for index, job in enumerate(selected_jobs, start=1):
        title = _as_text(job.get("title"), "Untitled job")
        company = _as_text(job.get("companyName"), "Unknown company")
        seniority = _as_text(job.get("seniority"))
        job_url = _as_text(job.get("guid"), "Not provided")
        description = _clean_html(job.get("description") or job.get("excerpt") or "")
        if len(description) > MAX_DESCRIPTION_CHARS:
            description = description[:MAX_DESCRIPTION_CHARS].rstrip() + (
                " [Description truncated. Open the full job post before deciding.]"
            )
        if not description:
            description = "Not provided"

        lines.extend([
            "",
            f"JOB {index}: {title} at {company}",
            f"Seniority: {seniority}",
            f"Employment type: {_as_text(job.get('employmentType'))}",
            f"Location restrictions: {_format_location_restrictions(job.get('locationRestrictions'))}",
            f"Timezone restrictions (UTC offsets): {_format_timezone_restrictions(job.get('timezoneRestrictions'))}",
            f"Categories: {_as_text(job.get('categories'))}",
            f"Salary: {_format_salary(job)}",
            f"Published: {_format_timestamp(job.get('pubDate'))}",
            f"Expires: {_format_timestamp(job.get('expiryDate'))}",
            f"Job URL: {job_url}",
            f"Application link: {_as_text(job.get('applicationLink'))}",
            f"Full description: {description}",
        ])

    if len(eligible_jobs) > len(selected_jobs):
        lines.extend([
            "",
            (
                f"Note: {len(eligible_jobs) - len(selected_jobs)} additional jobs were "
                "returned on this API page but were not included in this response."
            ),
        ])

    return "\n".join(lines)


def save_application(company: str, job_title: str, url: str, letter: str) -> str:
    """Save a draft letter and add a row to the tracker. It does NOT send anything."""
    FOLDER.mkdir(exist_ok=True)
    name = re.sub(r"[^a-z0-9]+", "-", f"{company} {job_title}".lower()).strip("-")[:80]
    (FOLDER / f"{name}.md").write_text(letter, encoding="utf-8")
    tracker = FOLDER / "tracker.csv"
    is_new = not tracker.exists()
    with tracker.open("a", newline="", encoding="utf-8") as f:
        row = csv.writer(f)
        if is_new:
            row.writerow(["date", "company", "job", "url", "status"])
        row.writerow([date.today(), company, job_title, url, "draft"])
    return f"Saved applications/{name}.md and updated the tracker."


# Name -> function. The agent looks tools up here.
FUNCTIONS = {"read_profile": read_profile, "search_jobs": search_jobs, "save_application": save_application}


def describe(name, description, **arguments):
    """Build the description of one tool that the model sees."""
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object",
                       "properties": {k: {"type": "string", "description": v} for k, v in arguments.items()},
                       "required": list(arguments)}}}


TOOLS = [
    describe("read_profile", "Read the user's skills, experience and what job they want."),
    describe(
        "search_jobs",
        "Search live remote jobs open to people in Pakistan. Returns job descriptions, seniority, location limits, categories, dates and links. Use short, broad keywords such as 'React' or 'Node.js'.",
        keyword="A short job keyword, e.g. 'React' or 'Node.js'",
    ),
    describe("save_application", "Save a draft application letter and add it to the tracker. Does not send it.",
             company="Company name", job_title="Job title", url="Link to the job", letter="The full draft letter"),
]
