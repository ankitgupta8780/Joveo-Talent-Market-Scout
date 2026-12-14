from agent.analyzer import analyze_node

sample_jobs = [
    {
        "id": "1",
        "title": "Python Developer",
        "company": "Company A",
        "location": "Bangalore",
        "description": "Python, JavaScript, React and SQL",
        "salary_min": 400000,
        "salary_max": 600000,
        "created": "2026-12-10T10:00:00Z"
    },
    {
        "id": "2",
        "title": "Backend Developer",
        "company": "Company B",
        "location": "Bangalore",
        "description": "Python, Java, Django and AWS",
        "salary_min": 600000,
        "salary_max": 800000,
        "created": "2026-12-09T10:00:00Z"
    },
    {
        "id": "3",
        "title": "Software Developer",
        "company": "Company C",
        "location": "Bangalore",
        "description": "JavaScript, Node.js and MongoDB",
        "salary_min": None,
        "salary_max": None,
        "created": "2026-12-08T10:00:00Z"
    }
]

result = analyze_node({
    "postings": sample_jobs,
    "currency": "INR",
    "run_notes": []
})

print("\nANALYZER TEST RESULTS")
print("---------------------")

print(result["analysis"])