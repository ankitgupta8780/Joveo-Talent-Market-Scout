from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from pathlib import Path

from agent.state import AgentState


# Load API key from the root .env file
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# Define the structure of our search plan
class SearchPlan(BaseModel):
    search_titles: list[str] = Field(
        description="Alternative job titles to search for"
    )
    date_posted: str = Field(
        description="How recently jobs should have been posted"
    )
    target_postings: int = Field(
        description="Target number of job postings to collect"
    )


# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite"
)

structured_llm = llm.with_structured_output(SearchPlan)


def planner_node(state: AgentState) -> dict:

    prompt = f"""
    Create a job search plan using these hiring requirements:

    Role: {state.get("role")}
    Location: {state.get("location")}
    Seniority: {state.get("seniority")}
    Work mode: {state.get("work_mode")}
    Currency: {state.get("currency")}

    Requirements:
    - Generate 3 to 5 relevant job title variations.
    - Include the original job title.
    - Use a recent posting window, preferably the last 30 days.
    - Set a target of 50 job postings.
    - Do not change the user's requested role or location.
    """

    result = structured_llm.invoke(prompt)

    return {
        "search_titles": result.search_titles,
        "date_posted": result.date_posted,
        "target_postings": result.target_postings,
        "run_notes": state.get("run_notes", [])
        + ["Job search plan generated."]
    }
