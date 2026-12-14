
from agent.analyzer import analyze_node

result = analyze_node({
    "currency": "INR",
    "postings": [
        {
            "salary_min": 400000,
            "salary_max": 600000,
            "salary_is_predicted": False
        },
        {
            "salary_min": 1000000,
            "salary_max": 1200000,
            "salary_is_predicted": True
        },
        {
            "salary_min": 800000,
            "salary_max": 900000,
            "salary_is_predicted": None
        }
    ],
    "run_notes": []
})

salary = result["analysis"]["salary"]

print("\nSALARY PREDICTION TEST")
print("----------------------")
print("Reliable salary records:", salary["disclosed_jobs"])
print("Predicted salaries excluded:", salary["predicted_salary_jobs_excluded"])
print("Unknown status excluded:", salary["unknown_prediction_status_jobs_excluded"])
print("Median salary:", salary["median_salary"])
print("Disclosure percentage:", salary["disclosure_percentage"])
