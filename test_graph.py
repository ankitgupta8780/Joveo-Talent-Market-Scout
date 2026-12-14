
from agent.graph import graph
import agent.collector as collector

from unittest.mock import patch
from types import SimpleNamespace
from langgraph.types import Command
import json


def fake_search(args):

    days = args["max_days_old"]

    start_id = {
        30: 0,
        60: 20,
        90: 40
    }[days]

    return [
        {
            "id": str(start_id + i),
            "title": "Python Developer",
            "company": f"Company {start_id + i}",
            "location": "Bangalore",
            "description": "Python, SQL, Django and AWS",
            "salary_min": 400000,
            "salary_max": 600000,
            "salary_is_predicted": "0",
            "created": "2026-12-10T10:00:00Z",
            "url": ""
        }
        for i in range(20)
    ]


tool_name = collector.search_jobs.name

fake_response = SimpleNamespace(
    tool_calls=[
        {
            "name": tool_name,
            "args": {}
        }
    ]
)


config = {
    "configurable": {
        "thread_id": "retry-simulation-2"
    }
}


print("\nTesting retry workflow...\n")


with patch.object(collector, "llm_with_tools") as mock_llm:
    with patch.object(collector, "search_jobs") as mock_tool:

        mock_llm.invoke.return_value = fake_response

        mock_tool.name = tool_name
        mock_tool.invoke.side_effect = fake_search

        result = graph.invoke(
            {
                "user_request": "I need a Python Developer in Bangalore",
                "retry_count": 0,
                "max_retries": 2,
                "postings": [],
                "run_notes": []
            },
            config=config
        )

        # Automatically approve the search plan interrupt
        if result.get("__interrupt__"):
            result = graph.invoke(
                Command(resume={"approved": True}),
                config=config
            )


print("\nWORKFLOW COMPLETED")
print("-------------------")

print("Total jobs:", len(result.get("postings", [])))
print("Retry count:", result.get("retry_count", 0))
print(
    "Last search window:",
    result.get("search_window_days", 0),
    "days"
)
print("Gemini tool requests:", mock_llm.invoke.call_count)

print("\nRun notes:")

for note in result.get("run_notes", []):
    print("-", note)


print("\nFINAL MARKET REPORT")
print("-------------------")

market_brief = result.get("market_brief", {})

print("\nJSON REPORT")
print("-----------")

print(json.dumps(
    market_brief.get("json", {}),
    indent=4
))


print("\nMARKDOWN REPORT")
print("----------------")

print(
    market_brief.get(
        "markdown",
        "No Markdown report generated."
    )
)
