# Joveo Talent Market Scout

An AI-powered Talent Market Research Agent built using **Python, LangGraph, Gemini, and the Adzuna Jobs API**.

Talent Market Scout helps recruiters and hiring teams understand the job market for a specific role and location. It collects real job postings, analyzes hiring demand, identifies frequently requested skills, evaluates salary trends, and generates a structured market research report.

## Key Features

- **Natural Language Intake:** Accepts hiring requests in plain English.
- **Human-in-the-Loop:** Asks clarification questions when required and pauses for approval of the generated search plan.
- **Intelligent Search Planning:** Generates relevant job title variations and selects a search date range and target number of postings.
- **Live Job Collection:** Fetches real job postings using the Adzuna API.
- **Retry and Search Expansion:** Broadens the search window from 30 to 60 and then 90 days when insufficient postings are found, with a maximum of two retries.
- **Duplicate Removal:** Prevents duplicate job postings from affecting analysis.
- **Market Demand Analysis:** Identifies total job volume, recent postings, and top hiring companies.
- **Salary Analysis:** Calculates salary statistics using reliable disclosed salary records while excluding predicted and unknown salary records.
- **Skills Analysis:** Identifies frequently requested skills and handles common skill aliases.
- **Batch Processing:** Processes large datasets in batches of up to 200 postings and merges the results.
- **Structured Reporting:** Generates a Pydantic-validated JSON report and a Markdown market research brief.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| LangGraph | Agent workflow orchestration |
| Gemini | Request understanding, search planning, and report generation |
| LangChain Tools | Job search API tool integration |
| Adzuna API | Live job posting collection |
| Pydantic | Structured data validation |
| Streamlit | User interface |

## Architecture

The agent follows a stateful LangGraph workflow:

1. **Intake:** Understands the hiring request and extracts relevant information.
2. **Clarification:** Checks whether essential information is missing.
3. **Human Clarification:** Pauses the workflow and collects the user's answers when necessary.
4. **Planner:** Generates job title variations, search duration, and target posting count.
5. **Plan Approval:** Shows the proposed search plan and waits for human approval.
6. **Collector:** Calls the Adzuna job search tool, collects postings, removes duplicates, and expands the search when needed.
7. **Analyzer:** Calculates hiring demand, salary statistics, employer distribution, and skill frequency.
8. **Report:** Generates the final structured JSON and Markdown report.

The workflow uses LangGraph's `MemorySaver` checkpointer, `interrupt()`, and `Command(resume=...)` to support pause-and-resume interactions.

## Project Structure

```text
Joveo-Talent-Market-Scout/
│
├── agent/
│   ├── __init__.py
│   ├── analyzer.py
│   ├── clarification.py
│   ├── collector.py
│   ├── graph.py
│   ├── intake.py
│   ├── jobs_tool.py
│   ├── planner.py
│   ├── report.py
│   └── state.py
│
├── app.py
├── .env.example
├── .gitignore
│
├── test_analyzer.py
├── test_batch_analyzer.py
├── test_collector_error.py
├── test_graph.py
├── test_live_collector.py
├── test_salary_prediction.py
└── test_zero_jobs.py
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/ankitgupta8780/Joveo-Talent-Market-Scout.git
cd Joveo-Talent-Market-Scout
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\Activate
```

### 3. Install dependencies

```bash
pip install langgraph langchain langchain-google-genai google-genai pydantic python-dotenv requests streamlit
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

Add your credentials:

```env
GOOGLE_API_KEY=your_google_api_key
APP_ID=your_adzuna_app_id
APP_KEY=your_adzuna_app_key
```

You need a Google Gemini API key and Adzuna API credentials.

**Never commit your `.env` file or expose your API keys publicly.**

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## Testing

The project includes tests for the main workflow and important edge cases.

Run individual tests using:

```bash
python test_graph.py
python test_batch_analyzer.py
python test_collector_error.py
python test_salary_prediction.py
python test_zero_jobs.py
```

The batch analyzer test uses 450 synthetic job postings to verify processing across multiple batches.

## Output

The agent generates:

- A structured JSON market report.
- A Markdown market research brief.
- Hiring demand and employer insights.
- Salary statistics and disclosure metrics.
- Frequently requested skills.
- Hiring outlook: **Favourable, Competitive, or Hard to fill**.
- Recommendations and workflow run notes.

## Future Improvements

- Parallel job collection for faster API processing.
- Persistent storage for previous market research runs.
- Long-term memory for recruiter preferences.
- More job data sources and additional market comparisons.

---

**Developed as a Talent Market Scout Agent project for the Joveo AI Enablement Engineer Fellowship.**