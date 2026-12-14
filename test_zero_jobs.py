
from agent.report import report_node

result = report_node({
    "role": "Python Developer",
    "location": "Bangalore",
    "seniority": "Not specified",
    "work_mode": "Not specified",
    "currency": "INR",
    "postings": [],
    "analysis": {
        "total_jobs": 0,
        "recent_jobs_last_30_days": 0,
        "salary_disclosed_count": 20,
        "minimum_salary": 400000,
        "q1_salary": 600000,
        "median_salary": 800000,
        "q3_salary": 1000000,
        "maximum_salary": 1500000,
        "currency": "INR",
        "salary_period": "Unknown",
        "top_skills": [
            {"skill": "Python", "count": 45},
            {"skill": "SQL", "count": 30},
            {"skill": "Django", "count": 20}
        ]
    },
    "run_notes": ["Test run: 50 jobs collected."],
    "search_window_days": 30
})

report = result["market_brief"]["json"]

print("\nNORMAL-JOBS TEST")
print("----------------")
print("Total jobs:", 50)
print("Hiring outlook:", report["hiring_outlook"]["status"])
print("Summary:", report["summary"])
print("Salary median:", report["recommendations"]["salary_band"]["median"])
print("\nMarkdown report:")
print(result["market_brief"]["markdown"])
