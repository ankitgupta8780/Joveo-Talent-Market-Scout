
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt

from agent.state import AgentState
from agent.intake import intake_node
from agent.clarification import clarification_node
from agent.planner import planner_node
from agent.collector import collector_node
from agent.analyzer import analyze_node
from agent.report import report_node


# 1. Human clarification node
def human_clarification_node(state: AgentState):

    answers = interrupt({
        "type": "clarification",
        "message": "More information is required.",
        "questions": state.get("clarification_questions", [])
    })

    return {
        "role": answers.get("role", state.get("role", "Not specified")),
        "location": answers.get("location", state.get("location", "Not specified")),
        "run_notes": state.get("run_notes", [])
        + ["User provided clarification."]
    }


# 2. Search plan approval node
def plan_approval_node(state: AgentState):

    approval = interrupt({
        "type": "search_plan_approval",
        "message": "Please review the search plan before job collection.",
        "search_titles": state.get("search_titles", []),
        "location": state.get("location"),
        "date_posted": state.get("date_posted"),
        "target_postings": state.get("target_postings", 50)
    })

    approved = approval.get("approved", False)

    note = (
        "User approved the search plan."
        if approved
        else "User rejected the search plan."
    )

    return {
        "plan_approved": approved,
        "run_notes": state.get("run_notes", []) + [note]
    }


# 3. Create graph
builder = StateGraph(AgentState)


# 4. Register workflow nodes
builder.add_node("intake", intake_node)
builder.add_node("clarification", clarification_node)
builder.add_node("human_clarification", human_clarification_node)
builder.add_node("planner", planner_node)
builder.add_node("plan_approval", plan_approval_node)
builder.add_node("collector", collector_node)
builder.add_node("analyzer", analyze_node)
builder.add_node("report", report_node)


# 5. Start workflow
builder.add_edge(START, "intake")
builder.add_edge("intake", "clarification")


# 6. Clarification routing
def route_after_clarification(state: AgentState):

    if state.get("is_request_clear", False):
        return "planner"

    return "human_clarification"


builder.add_conditional_edges(
    "clarification",
    route_after_clarification,
    {
        "planner": "planner",
        "human_clarification": "human_clarification"
    }
)

builder.add_edge("human_clarification", "clarification")


# 7. Search plan approval routing
def route_after_plan_approval(state: AgentState):

    if state.get("plan_approved", False):
        return "collector"

    return "end"


builder.add_edge("planner", "plan_approval")

builder.add_conditional_edges(
    "plan_approval",
    route_after_plan_approval,
    {
        "collector": "collector",
        "end": END
    }
)


# 8. Collection retry routing
def route_after_collection(state: AgentState):

    total_jobs = len(state.get("postings", []))
    target = state.get("target_postings", 50)
    days = state.get("search_window_days", 30)

    if total_jobs >= target:
        return "analyzer"

    if days < 90:
        return "collector"

    return "analyzer"


builder.add_conditional_edges(
    "collector",
    route_after_collection,
    {
        "collector": "collector",
        "analyzer": "analyzer"
    }
)


# 9. Final report
builder.add_edge("analyzer", "report")
builder.add_edge("report", END)


# 10. Checkpointing
checkpointer = MemorySaver()
graph = builder.compile(checkpointer=checkpointer)
