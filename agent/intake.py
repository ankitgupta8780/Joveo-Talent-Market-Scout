
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from pathlib import Path

from agent.state import AgentState

# Load API key from the root .env file
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


class HiringRequest(BaseModel):
    role: str = Field(default="Not specified")
    location: str = Field(default="Not specified")
    seniority: str = Field(default="Not specified")
    work_mode: str = Field(default="Not specified")
    currency: str = Field(default="INR")


llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
structured_llm = llm.with_structured_output(HiringRequest)


def intake_node(state: AgentState) -> dict:
    user_request = state["user_request"]

    prompt = f"""
    Extract hiring information from this user request.

    Identify:
    - Job role
    - Location
    - Seniority
    - Work mode
    - Currency

    Location handling:
    - Correct obvious spelling mistakes in city and location names.
    - Return the commonly accepted spelling of the intended location.
    - Do not guess if the intended location is unclear.
    - If no location is provided, use 'Not specified'.

    Do not invent missing hiring information.
    Use 'Not specified' when information is missing.

    User request: {user_request}
    """

    result = structured_llm.invoke(prompt)

    return {
        "role": result.role,
        "location": result.location,
        "seniority": result.seniority,
        "work_mode": result.work_mode,
        "currency": (
            result.currency
            if result.currency and result.currency.upper() != "NOT SPECIFIED"
            else "INR"
        ),
        "run_notes": state.get("run_notes", [])
        + ["Hiring request processed by intake node."],
    }
