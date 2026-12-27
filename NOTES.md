# Assumptions
- One complaint describes one issue, mostly in English.
- The provider offers an OpenAI-compatible API with tool calling.
- Costs share a single currency.

# Trade-offs
- SQLite needs no setup but suits low write volumes only.
- A plain tool loop instead of an agent framework: less code, easier to inspect, fewer features.
- Task 1 is a fixed pipeline with one LLM step, which is predictable but not autonomous.
- Validation guarantees the output's shape, not that the classification is correct.
- `generate_summary` takes the first two sentences: deterministic but simplistic.

# Production improvements
- A labelled complaint set to measure accuracy, especially missed High priority cases.
- Rule-based escalation for safety words (smoke, fire, gas leak).
- PostgreSQL, migrations, a REST API with authentication.
- Handling for provider outages (queue and retry), monitoring, cost tracking.
- Redaction of personal data in logs, and log rotation.
