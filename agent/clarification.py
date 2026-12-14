
from agent.state import AgentState


def clarification_node(state: AgentState) -> dict:
    questions = []

    role = state.get("role", "Not specified").strip().lower()
    location = state.get("location", "Not specified").strip().lower()

    vague_roles = {
        "engineer",
        "engineers",
        "engineering",
        "developer",
        "developers",
    }

    broad_locations = {
        "texas",
        "usa",
        "united states",
        "india",
    }

    if role == "not specified" or not role:
        questions.append(
            "What type of job role are you hiring for?"
        )
    elif role in vague_roles:
        questions.append(
            "Which engineering or development specialization do you need?"
        )

    if location == "not specified" or not location:
        questions.append(
            "Which city or location should we search in?"
        )
    elif location in broad_locations:
        questions.append(
            "Which city or region should we focus on?"
        )

    return {
        "is_request_clear": len(questions) == 0,
        "clarification_questions": questions,
        "run_notes": state.get("run_notes", [])
        + ["Hiring request checked for missing or vague information."]
    }
