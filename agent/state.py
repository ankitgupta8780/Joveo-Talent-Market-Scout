
from typing import TypedDict, Any


class AgentState(TypedDict, total=False):

    # 1. User's original hiring request
    user_request: str

    # 2. Hiring requirements
    role: str
    location: str
    seniority: str
    work_mode: str
    currency: str

    # 3. Human-in-the-loop clarification
    is_request_clear: bool
    clarification_questions: list[str]
    clarification_answers: dict[str, str]

    # 4. Search planning
    search_titles: list[str]
    date_posted: str
    target_postings: int
    search_window_days: int
    plan_approved: bool

    # 5. Job postings
    postings: list[dict[str, Any]]

    # 6. Search retry management
    retry_count: int
    max_retries: int

    # 7. Analysis and final report
    analysis: dict[str, Any]
    market_brief: dict[str, Any]

    # 8. Execution notes and errors
    run_notes: list[str]
    errors: list[str]
