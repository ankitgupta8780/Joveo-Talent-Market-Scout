
from langchain_google_genai import ChatGoogleGenerativeAI

from agent.state import AgentState
from agent.jobs_tool import search_jobs


# Initialize Gemini and bind the Adzuna Jobs API tool
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite"
)

llm_with_tools = llm.bind_tools([search_jobs])


def collector_node(state: AgentState) -> dict:

    # Keep jobs collected in previous attempts
    all_jobs = state.get("postings", []).copy()

    seen_ids = set()

    # Remember existing job IDs to prevent duplicates
    for job in all_jobs:
        job_id = job.get("id")

        if not job_id:
            job_id = (
                job.get("title", "").lower(),
                job.get("company", "").lower(),
                job.get("location", "").lower()
            )

        seen_ids.add(job_id)

    search_titles = state.get("search_titles", [])
    location = state.get("location", "")
    target = state.get("target_postings", 50)

    retry_count = state.get("retry_count", 0)
    max_retries = state.get("max_retries", 2)

    # Select the search window based on the current attempt
    search_windows = [30, 60, 90]
    days = search_windows[min(retry_count, 2)]

    run_notes = state.get("run_notes", []).copy()
    errors = state.get("errors", []).copy()

    if retry_count == 0:
        run_notes.append("Starting initial job search: last 30 days.")
    else:
        run_notes.append(
            f"Retry {retry_count}: searching the last {days} days."
        )

    # Search each planned job title using Gemini's tool calling
    for title in search_titles:

        try:
            response = llm_with_tools.invoke(
                f"""
                You are a job search assistant.

                You must call the search_jobs tool.

                Search requirements:
                Role: {title}
                Location: {location}
                Results per page: 50
                Page: 1
                Maximum job age: {days} days.

                Do not answer with text instead of calling the tool.
                """
            )

            # Verify that Gemini requested the correct tool
            tool_call = next(
                (
                    call for call in response.tool_calls
                    if call["name"] == search_jobs.name
                ),
                None
            )

            if tool_call is None:
                raise RuntimeError(
                    "Gemini did not request the search_jobs tool."
                )

            # Keep the actual search requirements controlled
            tool_args = {
                **tool_call["args"],
                "role": title,
                "location": location,
                "results_per_page": 50,
                "page": 1,
                "max_days_old": days
            }

            # Execute the requested LangChain tool
            jobs = search_jobs.invoke(tool_args)

        except Exception as error:
            error_message = (
                f"Search failed for '{title}': "
                f"{type(error).__name__}. "
                "Will continue with other job titles."
            )

            errors.append(error_message)
            run_notes.append(error_message)
            continue

        # Remove duplicate job postings
        for job in jobs:

            job_id = job.get("id")

            if not job_id:
                job_id = (
                    job.get("title", "").lower(),
                    job.get("company", "").lower(),
                    job.get("location", "").lower()
                )

            if job_id not in seen_ids:
                seen_ids.add(job_id)
                all_jobs.append(job)

        if len(all_jobs) >= target:
            break

    run_notes.append(
        f"Total unique jobs collected: {len(all_jobs)} "
        f"after searching the last {days} days."
    )

    # Increase retry count only when another retry is needed
    if len(all_jobs) < target and retry_count < max_retries:
        retry_count += 1

    return {
        "postings": all_jobs,
        "retry_count": retry_count,
        "max_retries": max_retries,
        "search_window_days": days,
        "run_notes": run_notes,
        "errors": errors
    }
