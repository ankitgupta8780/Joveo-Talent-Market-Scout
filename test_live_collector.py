from agent.analyzer import analyze_node
from agent.collector import collector_node

result = collector_node({
    "search_titles": ["Python Developer"],
    "location": "Bangalore",
    "target_postings": 5,
    "retry_count": 0,
    "max_retries": 2,
    "postings": [],
    "run_notes": [],
    "errors": []
})

print("\nLIVE API TEST")
print("-------------")
print("Jobs collected:", len(result["postings"]))
print("Errors:", result["errors"])

for job in result["postings"][:5]:
    print(
        job.get("title"),
        "|",
        job.get("company"),
        "|",
        "Salary Min:", job.get("salary_min"),
        "|",
        "Salary Max:", job.get("salary_max"),
        "|",
        "Predicted:", job.get("salary_is_predicted")
    )
    print("Raw value:", repr(job.get("salary_is_predicted")))
    print("Data type:", type(job.get("salary_is_predicted")))
    
analysis_result = analyze_node({
    "postings": result["postings"],
    "currency": "INR",
    "run_notes": result.get("run_notes", [])
})

salary = analysis_result["analysis"]["salary"]

print("\nLIVE SALARY ANALYSIS")
print("--------------------")
print("Reliable salary records:", salary["disclosed_jobs"])
print("Predicted salaries excluded:", salary["predicted_salary_jobs_excluded"])
print("Unknown status excluded:", salary["unknown_prediction_status_jobs_excluded"])
print("Median salary:", salary["median_salary"])
print("Disclosure percentage:", salary["disclosure_percentage"])    