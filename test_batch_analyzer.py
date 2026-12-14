
from agent.analyzer import analyze_node


# Generate 450 synthetic job postings
postings = []

for i in range(450):
    postings.append({
        "id": str(i),
        "title": "Python Developer",
        "company": f"Company {i % 15}",
        "location": "Bangalore",
        "description": "Python, SQL, Django and AWS",
        "salary_min": 400000,
        "salary_max": 600000,
        "salary_is_predicted": "0",
        "created": "2026-12-10T10:00:00Z",
        "url": ""
    })


# Run analyzer
result = analyze_node({
    "postings": postings,
    "run_notes": []
})

analysis = result["analysis"]
salary = analysis["salary"]
notes = result["run_notes"]

print("\nBATCH ANALYZER TEST")
print("-------------------")

print("Total jobs:", analysis["total_jobs"])
print("Top employers:", analysis["top_employers"])
print("Reliable salary records:", salary["disclosed_jobs"])
print("Median salary:", salary["median_salary"])
print("Top skills:", analysis["top_skills"])

print("\nRun notes:")
for note in notes:
    print("-", note)


# Validate all expected results
assert analysis["total_jobs"] == 450
assert salary["disclosed_jobs"] == 450
assert salary["median_salary"] == 500000.0
assert len(analysis["top_employers"]) == 5
assert len(analysis["top_skills"]) == 4

assert any(
    "Analyzed 450 postings in 3 batch(es)" in note
    for note in notes
)

print("\nSUCCESS: All 450 postings were analyzed across 3 batches!")
