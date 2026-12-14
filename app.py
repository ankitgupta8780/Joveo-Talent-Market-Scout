
import uuid
import streamlit as st

from langgraph.types import Command
from agent.graph import graph


st.set_page_config(
    page_title="Talent Market Scout",
    page_icon="🔎",
    layout="wide"
)

st.title("🔎 Talent Market Scout")
st.caption("AI-powered hiring market research using real job market data.")
st.divider()


# Initialize session state
if "thread_id" not in st.session_state:
    st.session_state.thread_id = None

if "paused" not in st.session_state:
    st.session_state.paused = False

if "result" not in st.session_state:
    st.session_state.result = None


def show_result(result):
    st.session_state.result = result
    st.session_state.paused = False
    st.rerun()


def start_new_research():
    st.session_state.thread_id = None
    st.session_state.paused = False
    st.session_state.result = None
    st.rerun()


def resume_workflow(response, config):
    with st.spinner("Resuming your market research..."):
        try:
            result = graph.invoke(
                Command(resume=response),
                config=config
            )

            if "__interrupt__" in result:
                st.session_state.paused = True
                st.rerun()
            else:
                show_result(result)

        except Exception as error:
            st.error(f"Workflow failed: {error}")


# New hiring request
if st.session_state.thread_id is None:

    st.header("Hiring Request")

    user_request = st.text_area(
        "Describe your hiring requirement",
        placeholder="Example: I need a Python Developer in Bangalore",
        height=120
    )

    if st.button("Start Market Research", type="primary"):

        if not user_request.strip():
            st.warning("Please enter a hiring requirement.")

        else:
            thread_id = str(uuid.uuid4())
            st.session_state.thread_id = thread_id

            config = {
                "configurable": {
                    "thread_id": thread_id
                }
            }

            with st.spinner("Processing your hiring request..."):

                try:
                    result = graph.invoke(
                        {
                            "user_request": user_request,
                            "postings": [],
                            "run_notes": [],
                            "errors": [],
                            "retry_count": 0,
                            "max_retries": 2
                        },
                        config=config
                    )

                    if "__interrupt__" in result:
                        st.session_state.paused = True
                        st.rerun()
                    else:
                        show_result(result)

                except Exception as error:
                    st.error(f"Workflow failed: {error}")


# Handle workflow interruptions
if st.session_state.paused:

    config = {
        "configurable": {
            "thread_id": st.session_state.thread_id
        }
    }

    snapshot = graph.get_state(config)

    if snapshot.interrupts:

        interrupt_data = snapshot.interrupts[0].value
        interrupt_type = interrupt_data.get("type", "clarification")

        # Human clarification
        if interrupt_type == "clarification":

            st.header("Additional Information Required")

            st.info(
                interrupt_data.get(
                    "message",
                    "Please provide more information."
                )
            )

            questions = interrupt_data.get("questions", [])

            with st.form("clarification_form"):

                answers = {}

                for index, question in enumerate(questions):

                    answer = st.text_input(
                        question,
                        key=f"clarification_answer_{index}"
                    )

                    normalized = question.lower()

                    # Identify which field the question is asking about
                    if any(word in normalized for word in [
                        "role", "specialization", "engineering",
                        "development", "developer"
                    ]):
                        answers["role"] = answer

                    elif any(word in normalized for word in [
                        "location", "city", "region", "country"
                    ]):
                        answers["location"] = answer

                submitted = st.form_submit_button("Submit Answers")

                if submitted:

                    if not answers or not all(
                        value.strip() for value in answers.values()
                    ):
                        st.warning("Please answer all the questions.")

                    else:
                        resume_workflow(answers, config)

        # Search plan approval
        elif interrupt_type == "search_plan_approval":

            st.header("Review Search Plan")

            st.info(
                interrupt_data.get(
                    "message",
                    "Please review the plan."
                )
            )

            st.write("**Job titles to search:**")

            for title in interrupt_data.get("search_titles", []):
                st.write(f"- {title}")

            st.write("**Location:**", interrupt_data.get("location"))
            st.write("**Posting date range:**", interrupt_data.get("date_posted"))
            st.write(
                "**Target job postings:**",
                interrupt_data.get("target_postings", 50)
            )

            st.divider()

            col1, col2 = st.columns(2)

            with col1:
                if st.button("Approve & Start Search", type="primary"):
                    resume_workflow({"approved": True}, config)

            with col2:
                if st.button("Reject Search Plan"):
                    resume_workflow({"approved": False}, config)


# Display completed result
if st.session_state.result:

    result = st.session_state.result

    with st.expander("Search Diagnostics"):
        st.write("Search titles:", result.get("search_titles", []))
        st.write("Location:", result.get("location"))
        st.write("Errors:", result.get("errors", []))

    st.divider()
    st.success("Market research completed!")

    st.subheader("Market Report")

    st.write(
        "Total jobs collected:",
        len(result.get("postings", []))
    )

    market_brief = result.get("market_brief", {})

    if market_brief.get("json"):
        st.json(market_brief["json"])

    if market_brief.get("markdown"):
        st.subheader("Hiring Brief")
        st.markdown(market_brief["markdown"])

    st.divider()

    if st.button("Start New Research", type="primary"):
        start_new_research()
