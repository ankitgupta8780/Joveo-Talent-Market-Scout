from agent.state import AgentState


def clarification_node(state: AgentState) -> dict:

    questions = []

    # Job role is essential
    if state.get("role", "Not specified") == "Not specified":
        questions.append("What type of job role are you hiring for?")

    # Location is essential
    if state.get("location", "Not specified") == "Not specified":
        questions.append("Which city or location should we search in?")

    return {
        "is_request_clear": len(questions) == 0,
        "clarification_questions": questions,
        "run_notes": state.get("run_notes", [])
        + ["Hiring request checked for missing information."]
    }