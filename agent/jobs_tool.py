import os
import requests

from dotenv import load_dotenv
from pathlib import Path
from langchain.tools import tool


# Load API credentials
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


APP_ID = os.getenv("APP_ID")
APP_KEY = os.getenv("APP_KEY")


@tool
def search_jobs(
    role: str,
    location: str,
    results_per_page: int = 50,
    page: int = 1,
    max_days_old: int = 30
) -> list[dict]:
    """
    Search real job postings using the Adzuna Jobs API.

    Args:
        role: Job title to search for.
        location: City or location for the job search.
        results_per_page: Number of results to retrieve.
        page: Search results page number.
    """

    if not APP_ID or not APP_KEY:
        raise ValueError("Adzuna API credentials are missing.")

    url = (
        f"https://api.adzuna.com/v1/api/jobs/in/search/{page}"
    )

    params = {
        "app_id": APP_ID,
        "app_key": APP_KEY,
        "what": role,
        "where": location,
        "results_per_page": results_per_page,
        "max_days_old": max_days_old,
        "content-type": "application/json"
    }

    response = requests.get(
        url,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    jobs = []

    for job in data.get("results", []):

        jobs.append({
            "id": str(job.get("id", "")),
            "title": job.get("title", ""),
            "company": job.get("company", {}).get("display_name", ""),
            "location": job.get("location", {}).get("display_name", ""),
            "description": job.get("description", ""),
            "salary_min": job.get("salary_min"),
            "salary_max": job.get("salary_max"),
            "salary_is_predicted": job.get("salary_is_predicted"),
            "created": job.get("created", ""),
            "url": job.get("redirect_url", "")
        })

    return jobs
