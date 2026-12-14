# Talent Market Scout — Architecture Overview

## 1. Overview

Talent Market Scout is an AI-powered hiring market research agent built using Python, LangGraph, Gemini, and the Adzuna Jobs API. It accepts natural-language hiring requests, collects real job postings, analyzes market trends, and generates structured JSON and Markdown reports.

## 2. Architecture

The application uses a stateful LangGraph workflow with a shared typed `AgentState`.

**Workflow:**

1. **Intake:** Gemini extracts the job role, location, seniority, work mode, and currency from the user's request.
2. **Clarification:** Checks for missing or vague essential information. If clarification is required, the workflow pauses using LangGraph's `interrupt()`.
3. **Human Clarification:** The user supplies the missing information. The workflow resumes using `Command(resume=...)` and the same thread ID.
4. **Planner:** Gemini generates relevant job-title variations, a posting date range, and a target posting count.
5. **Plan Approval:** The workflow pauses again to let the user review and approve the proposed search plan.
6. **Collector:** A LangChain `@tool` calls the Adzuna API to retrieve real job postings. Results are deduplicated, and the search window expands from 30 to 60 and 90 days when necessary, with a maximum of two retries.
7. **Analyzer:** Deterministic Python logic calculates job volume, recent postings, employer distribution, skill frequency, and salary statistics. Large datasets are processed in batches of up to 200 postings.
8. **Report:** Gemini generates a Pydantic-validated structured report and a Markdown hiring brief.

## 3. State Management and Human-in-the-Loop

The graph uses a TypedDict-based `AgentState` to share data between nodes.

LangGraph's `MemorySaver` checkpointer stores workflow state. A unique `thread_id` maintains the same workflow across interruptions.

Two human-in-the-loop checkpoints are implemented:
- Clarification of incomplete or vague hiring requests.
- Approval or rejection of the generated search plan.

## 4. External Integration

- **Gemini:** Natural-language request extraction, search planning, and report generation.
- **Adzuna API:** Live job posting collection through a LangChain tool.
- **Streamlit:** User interface for submitting requests, answering clarification questions, approving search plans, and viewing reports.

## 5. Reliability and Edge Cases

The implementation includes:
- Duplicate posting removal.
- Search expansion with a maximum of two retries.
- Per-title API error handling.
- Salary validation and exclusion of predicted or unknown-status records.
- Explicit disclosure when salary data is insufficient.
- Zero-job report handling without fabricated market conclusions.
- Batch analysis for datasets exceeding 200 postings.

## 6. Output

Each completed workflow produces a structured JSON report and a Markdown hiring brief containing market insights, salary statistics where supported by data, skills, recommendations, hiring outlook, assumptions, and run notes.

