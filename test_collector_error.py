
from unittest.mock import patch
from types import SimpleNamespace

import agent.collector as collector


def fake_search(args):
    if args["role"] == "Python Developer":
        raise TimeoutError("Simulated API timeout")

    return [
        {
            "id": "101",
            "title": "Backend Developer",
            "company": "Test Company",
            "location": "Bangalore",
            "description": "Python and SQL",
            "salary_min": None,
            "salary_max": None,
            "created": "2026-12-10T10:00:00Z"
        }
    ]


fake_response = SimpleNamespace(
    tool_calls=[
        {
            "name": collector.search_jobs.name,
            "args": {}
        }
    ]
)


test_state = {
    "search_titles": ["Python Developer", "Backend Developer"],
    "location": "Bangalore",
    "target_postings": 10,
    "retry_count": 0,
    "max_retries": 2,
    "postings": [],
    "run_notes": [],
    "errors": []
}


# Replace complete objects instead of their internal methods
with patch.object(collector, "llm_with_tools") as mock_llm:
    with patch.object(collector, "search_jobs") as mock_tool:

        mock_llm.invoke.return_value = fake_response
        mock_tool.name = "search_jobs"
        mock_tool.invoke.side_effect = fake_search

        result = collector.collector_node(test_state)


print("\nTOOL INTEGRATION TEST RESULTS")
print("-----------------------------")
print("Gemini tool requests:", mock_llm.invoke.call_count)
print("Collected jobs:", len(result["postings"]))
print("Retry count:", result["retry_count"])
print("Errors:", result["errors"])
print("Run notes:", result["run_notes"])
