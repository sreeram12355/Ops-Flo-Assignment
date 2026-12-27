"""Task 5 tools: strict argument schemas, functions and a registry."""
from pydantic import BaseModel, ConfigDict, Field


class Strict(BaseModel):
    # strict: "5" is not accepted as 5. forbid: unknown arguments are rejected.
    model_config = ConfigDict(strict=True, extra="forbid", allow_inf_nan=False)


class DowntimeArgs(Strict):
    hours: float = Field(ge=0, le=8760)
    cost_per_hour: float = Field(ge=0)


class RepairArgs(Strict):
    parts_cost: float = Field(ge=0)
    labor_cost: float = Field(ge=0)


class SummaryArgs(Strict):
    report_text: str = Field(min_length=1, max_length=5000)


def calculate_downtime(a: DowntimeArgs) -> dict:
    return {"downtime_cost": round(a.hours * a.cost_per_hour, 2)}


def estimate_repair_cost(a: RepairArgs) -> dict:
    return {"repair_cost": round(a.parts_cost + a.labor_cost, 2)}


def generate_summary(a: SummaryArgs) -> dict:
    """Extractive summary (first two sentences): deterministic, no second LLM call."""
    text = " ".join(a.report_text.split())
    sentences = [s.strip() for s in text.replace("!", ".").replace("?", ".").split(". ") if s.strip()]
    summary = ". ".join(sentences[:2]).rstrip(".") + "."
    return {"summary": summary, "word_count": len(text.split())}


REGISTRY = {
    "calculate_downtime": (DowntimeArgs, calculate_downtime, "Cost of equipment downtime."),
    "estimate_repair_cost": (RepairArgs, estimate_repair_cost, "Total repair cost from parts and labour."),
    "generate_summary": (SummaryArgs, generate_summary, "Summarise a maintenance report."),
}


def tool_specs() -> list:
    """Build the tool definitions from the Pydantic models (single source of truth)."""
    return [{"type": "function", "function": {
        "name": name, "description": desc, "parameters": model.model_json_schema()}}
        for name, (model, _, desc) in REGISTRY.items()]
