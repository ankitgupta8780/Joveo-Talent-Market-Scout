
from collections import Counter
from datetime import datetime, timezone
from statistics import median
import re

from agent.state import AgentState


BATCH_SIZE = 200

SKILL_ALIASES = {
    "python": ["python"],
    "java": ["java"],
    "javascript": ["javascript", "js"],
    "react": ["react", "react.js", "reactjs"],
    "node.js": ["node.js", "nodejs"],
    "sql": ["sql"],
    "postgresql": ["postgresql", "postgres"],
    "mongodb": ["mongodb"],
    "aws": ["aws", "amazon web services"],
    "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s"],
    "django": ["django"],
    "fastapi": ["fastapi"],
    "flask": ["flask"],
    "machine learning": ["machine learning"],
    "pytorch": ["pytorch"],
    "tensorflow": ["tensorflow"],
    "git": ["git"],
    "linux": ["linux"],
    "html": ["html"],
    "css": ["css"],
}


def calculate_percentile(values: list[float], percentile: float):
    if not values:
        return None

    sorted_values = sorted(values)

    if len(sorted_values) == 1:
        return sorted_values[0]

    position = (len(sorted_values) - 1) * percentile
    lower_index = int(position)
    upper_index = min(lower_index + 1, len(sorted_values) - 1)
    fraction = position - lower_index

    result = (
        sorted_values[lower_index] * (1 - fraction)
        + sorted_values[upper_index] * fraction
    )

    return round(result, 2)


def analyze_node(state: AgentState) -> dict:

    postings = state.get("postings", [])
    total_jobs = len(postings)

    # Split postings into batches of 200
    batches = [
        postings[i:i + BATCH_SIZE]
        for i in range(0, total_jobs, BATCH_SIZE)
    ]

    employer_counts = Counter()
    skill_counts = Counter()

    salary_midpoints = []
    salary_minimums = []
    salary_maximums = []

    predicted_salary_count = 0
    unknown_prediction_status_count = 0
    recent_jobs = 0

    current_time = datetime.now(timezone.utc)

    # Analyze each batch and merge its results
    for batch in batches:

        batch_employers = Counter()

        for job in batch:

            # Employer counts
            company = job.get("company", "").strip()

            if company:
                batch_employers[company] += 1

            # Recent posting analysis
            created = job.get("created", "")

            try:
                posted_date = datetime.fromisoformat(
                    created.replace("Z", "+00:00")
                )

                if posted_date.tzinfo is None:
                    posted_date = posted_date.replace(tzinfo=timezone.utc)

                days_old = (
                    current_time - posted_date
                ).total_seconds() / 86400

                if 0 <= days_old <= 30:
                    recent_jobs += 1

            except (ValueError, TypeError, AttributeError):
                pass

            # Salary analysis
            prediction_status = job.get("salary_is_predicted")

            if prediction_status in (1, True, "1", "true", "True"):
                predicted_salary_count += 1
                continue

            if prediction_status not in (0, False, "0", "false", "False"):
                unknown_prediction_status_count += 1
                continue

            minimum = job.get("salary_min")
            maximum = job.get("salary_max")

            if minimum is None or maximum is None:
                continue

            try:
                minimum = float(minimum)
                maximum = float(maximum)

                if minimum <= 0 or maximum < minimum:
                    continue

                salary_minimums.append(minimum)
                salary_maximums.append(maximum)

                salary_midpoints.append((minimum + maximum) / 2)

            except (ValueError, TypeError):
                continue

            # Skill counts: at most once per posting
            description = job.get("description", "").lower()
            title = job.get("title", "").lower()
            job_text = title + " " + description

            for skill, aliases in SKILL_ALIASES.items():

                for alias in aliases:

                    pattern = (
                        r"(?<![a-z0-9])"
                        + re.escape(alias.lower())
                        + r"(?![a-z0-9])"
                    )

                    if re.search(pattern, job_text):
                        skill_counts[skill] += 1
                        break

        # Merge employer counts from this batch
        employer_counts.update(batch_employers)

    # Calculate final salary statistics across ALL batches
    salary_count = len(salary_midpoints)

    salary_analysis = {
        "disclosed_jobs": salary_count,
        "predicted_salary_jobs_excluded": predicted_salary_count,
        "unknown_prediction_status_jobs_excluded": unknown_prediction_status_count,
        "disclosure_percentage": (
            round(salary_count / total_jobs * 100, 2)
            if total_jobs else 0
        ),
        "minimum_salary": (
            round(min(salary_minimums), 2)
            if salary_minimums else None
        ),
        "q1_salary": calculate_percentile(salary_midpoints, 0.25),
        "median_salary": (
            round(median(salary_midpoints), 2)
            if salary_midpoints else None
        ),
        "q3_salary": calculate_percentile(salary_midpoints, 0.75),
        "maximum_salary": (
            round(max(salary_maximums), 2)
            if salary_maximums else None
        ),
        "currency": state.get("currency", "Unknown"),
        "period": "Unknown",
    }

    analysis = {
        "total_jobs": total_jobs,
        "recent_jobs_last_30_days": recent_jobs,
        "top_employers": [
            {"company": company, "job_count": count}
            for company, count in employer_counts.most_common(5)
        ],
        "salary": salary_analysis,
        "top_skills": [
            {"skill": skill, "job_count": count}
            for skill, count in skill_counts.most_common(10)
        ],
    }

    return {
        "analysis": analysis,
        "run_notes": state.get("run_notes", [])
        + [
            f"Analyzed {total_jobs} postings in {len(batches)} batch(es) of up to {BATCH_SIZE}."
        ]
        + ["Job market analysis completed."],
    }
