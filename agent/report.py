
from typing import Literal
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from pathlib import Path

from agent.state import AgentState

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


class Insight(BaseModel):
    finding: str = Field(description="A key finding from the job market data")
    confidence: Literal["High", "Medium", "Low"]
    evidence_count: int


class SalaryBand(BaseModel):
    minimum: float | None = None
    q1: float | None = None
    median: float | None = None
    q3: float | None = None
    maximum: float | None = None

    reliable_salary_records: int = Field(
        description="Number of verified, non-predicted salary records used"
    )
    predicted_salary_records_excluded: int = Field(
        description="Number of predicted salary records excluded"
    )
    unknown_status_records_excluded: int = Field(
        description="Number of salary records with unknown prediction status excluded"
    )

    currency: str
    period: str = Field(description="Salary period, or Unknown if not available")
    explanation: str


class Recommendations(BaseModel):
    suggested_title: str
    salary_band: SalaryBand
    top_skills_for_job_description: list[str]


class HiringOutlook(BaseModel):
    status: Literal["Favourable", "Competitive", "Hard to fill", "Insufficient Data"]
    reason: str


class MarketReport(BaseModel):
    summary: str
    insights: list[Insight]
    recommendations: Recommendations
    hiring_outlook: HiringOutlook
    run_notes: list[str]
    assumptions: list[str]


llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
structured_llm = llm.with_structured_output(MarketReport)


def report_node(state: AgentState) -> dict:
    analysis = state.get("analysis", {})
    total_jobs = analysis.get("total_jobs", len(state.get("postings", [])))

    prompt = f"""
    You are a job market research analyst.

    Create a hiring market report using ONLY the data provided below.

    HIRING REQUIREMENTS:
    Role: {state.get("role")}
    Location: {state.get("location")}
    Seniority: {state.get("seniority")}
    Work mode: {state.get("work_mode")}
    Currency: {state.get("currency")}

    MARKET DATA:
    {analysis}

    INSTRUCTIONS:

    1. Write a clear summary in 2-3 sentences.

    2. Identify important market insights.
       Every insight must include confidence and evidence count.
       Never invent statistics.

    3. Provide hiring recommendations.
       Suggest a suitable job title.
       Recommend salary only when reliable data exists.

       Map salary fields exactly:
       minimum_salary -> minimum
       q1_salary -> q1
       median_salary -> median
       q3_salary -> q3
       maximum_salary -> maximum

       Map salary record counts exactly:
       disclosed_jobs -> reliable_salary_records
       predicted_salary_jobs_excluded -> predicted_salary_records_excluded
       unknown_prediction_status_jobs_excluded -> unknown_status_records_excluded

       Q1-Q3 represents the middle 50% of reliable job posting salary midpoints.
       Never invent missing salary values or record counts.
       If no reliable salary records exist, set all salary values to null.
       If salary information is unavailable, explain this clearly.

    4. Hiring outlook must be exactly one of:
       Favourable, Competitive, Hard to fill, Insufficient Data.

       If there are zero job postings, the outlook MUST be
       Insufficient Data. Zero postings do not prove that a role
       is hard to fill.

    5. Include execution notes and assumptions.

    6. Never invent market statistics, salary figures, or evidence.

    Return the report in the required structured format.
    """

    result = structured_llm.invoke(prompt)
    report_json = result.model_dump()

    # Enforce reliable reporting when no jobs were collected
    if total_jobs == 0:
        report_json["summary"] = (
            f"No matching job postings were collected for "
            f"{state.get('role')} in {state.get('location')}. "
            "There is insufficient evidence to determine hiring "
            "demand, employer activity, or salary benchmarks."
        )

        report_json["insights"] = [
            {
                "finding": (
                    "No matching job postings were found in the "
                    "current search dataset."
                ),
                "confidence": "High",
                "evidence_count": 0,
            }
        ]

        report_json["recommendations"]["suggested_title"] = state.get(
            "role", "Not specified"
        )

        report_json["recommendations"]["salary_band"] = {
            "minimum": None,
            "q1": None,
            "median": None,
            "q3": None,
            "maximum": None,
            "reliable_salary_records": 0,
            "predicted_salary_records_excluded": 0,
            "unknown_status_records_excluded": 0,
            "currency": state.get("currency", "INR"),
            "period": "Unknown",
            "explanation": (
                "No job postings were collected, so a reliable "
                "salary recommendation cannot be made."
            ),
        }

        report_json["recommendations"]["top_skills_for_job_description"] = []

        report_json["hiring_outlook"] = {
            "status": "Insufficient Data",
            "reason": (
                "The search returned zero matching postings. "
                "This does not establish that the role is hard to fill. "
                "Try broader job titles, another location, or another "
                "job data source."
            ),
        }

        report_json["assumptions"] = [
            "Insufficient data: zero matching postings were collected."
        ]

    actual_notes = state.get("run_notes", []).copy()
    actual_notes.append("Structured JSON and Markdown reports generated.")

    report_json["run_notes"] = actual_notes

    report_json["assumptions"].append(
        f"Total collected postings: {total_jobs}."
    )

    report_json["assumptions"].append(
        f"Postings from the last 30 days: "
        f"{analysis.get('recent_jobs_last_30_days', 0)}."
    )

    report_json["assumptions"].append(
        f"Final search window: {state.get('search_window_days', 30)} days."
    )

    markdown_report = generate_markdown_report(report_json)

    return {
        "market_brief": {"json": report_json, "markdown": markdown_report},
        "run_notes": actual_notes,
    }


def generate_markdown_report(report: dict) -> str:
    recommendations = report["recommendations"]
    salary = recommendations["salary_band"]
    outlook = report["hiring_outlook"]

    markdown = f"""
# Talent Market Scout — Hiring Brief

## Executive Summary

{report["summary"]}

## Market Insights
"""

    for insight in report["insights"]:
        markdown += f"""
### {insight["finding"]}

- Confidence: {insight["confidence"]}
- Supporting job postings: {insight["evidence_count"]}
"""

    markdown += f"""
## Hiring Recommendations

- **Suggested Job Title:** {recommendations["suggested_title"]}

### Recommended Salary Band

- Reliable salary records used: {salary["reliable_salary_records"]}
- Predicted salary records excluded: {salary["predicted_salary_records_excluded"]}
- Unknown prediction status records excluded: {salary["unknown_status_records_excluded"]}
"""

    if salary["median"] is not None:
        markdown += f"""
- Minimum: {salary["minimum"]} {salary["currency"]}
- Q1 (25th percentile): {salary["q1"]} {salary["currency"]}
- Median: {salary["median"]} {salary["currency"]}
- Q3 (75th percentile): {salary["q3"]} {salary["currency"]}
- Maximum: {salary["maximum"]} {salary["currency"]}
- Middle 50%: {salary["q1"]} – {salary["q3"]} {salary["currency"]}
- Period: {salary["period"]}
- Explanation: {salary["explanation"]}
"""
    else:
        markdown += f"""
Salary data is unavailable or insufficient for a reliable recommendation.

Explanation: {salary["explanation"]}
"""

    markdown += "\n### Top Skills for Job Description\n"

    for skill in recommendations["top_skills_for_job_description"]:
        markdown += f"- {skill}\n"

    markdown += f"""
## Hiring Outlook

**{outlook["status"]}**

{outlook["reason"]}

## Run Notes
"""

    for note in report["run_notes"]:
        markdown += f"- {note}\n"

    markdown += "\n## Assumptions\n"

    for assumption in report["assumptions"]:
        markdown += f"- {assumption}\n"

    return markdown
