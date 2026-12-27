# AI Developer Technical Assessment: Tasks 1 and 5

## Setup (Python 3.10+)
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env    # fill in, then: source .env

On Windows PowerShell, set the variables with `$env:LLM_API_KEY="..."` and `$env:LLM_MODEL="..."`.

## Run (from the project root)
    python -m task1_maintenance_agent.agent "Pump 2 is leaking oil and vibrating"
    python -m task1_maintenance_agent.agent --file samples/complaints.txt
    python -m task5_tool_calling.app "Downtime was 4 hours at 2500 per hour"
    python -m pytest        # offline, no API key needed

Task 1 stores rows in `maintenance.db`. Task 5 logs to the console and `tool_calls.log`.

## How it works
**Task 1:** input check -> LLM -> Pydantic validation (one retry with the error) -> SQLite.
If both attempts fail, the row is saved as Unknown/Medium with `needs_review` set.

**Task 5:** the model chooses a tool -> arguments are validated strictly -> the function runs
-> the result goes back to the model -> structured JSON is returned. At most 5 rounds.
Tool results in the JSON come from code; `answer` is the model's wording.

Sample inputs and expected outputs are in `samples/`. Design notes are in `NOTES.md`.
