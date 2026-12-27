"""Task 5: the model picks tools; arguments are validated before execution."""
import argparse
import json
import logging

from pydantic import ValidationError

from common.llm import get_client
from task5_tool_calling.tools import REGISTRY, tool_specs

log = logging.getLogger("tool_calling")

SYSTEM_PROMPT = ("You are a maintenance assistant. Use the tools for calculations and summaries. "
                 "Never invent missing numbers; ask for them. Answer directly if no tool applies.")


def execute(name: str, raw_args: str) -> dict:
    """Validate and run one tool call. Errors are returned so the model can correct itself."""
    if name not in REGISTRY:
        return {"ok": False, "error": f"Unknown tool: {name}"}
    schema, func, _ = REGISTRY[name]
    try:
        args = schema.model_validate_json(raw_args)
    except ValidationError as err:
        return {"ok": False, "error": err.errors(include_url=False, include_context=False, include_input=False)}
    return {"ok": True, "result": func(args)}


def run(client, model: str, query: str, max_rounds: int = 5) -> dict:
    messages = [{"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": query}]
    calls = []
    for _ in range(max_rounds):
        msg = client.chat.completions.create(
            model=model, messages=messages, tools=tool_specs(), temperature=0
        ).choices[0].message

        if not msg.tool_calls:
            output = {"query": query, "status": "completed", "tool_calls": calls, "answer": msg.content}
            log.info("final_response=%s", json.dumps(output))
            return output

        messages.append({"role": "assistant", "content": msg.content, "tool_calls": [
            {"id": c.id, "type": "function",
             "function": {"name": c.function.name, "arguments": c.function.arguments}}
            for c in msg.tool_calls]})
        for c in msg.tool_calls:
            name, raw = c.function.name, c.function.arguments
            log.info("model_decision=call_tool name=%s arguments=%s", name, raw)
            outcome = execute(name, raw)
            log.info("tool_outcome=%s", json.dumps(outcome))
            calls.append({"tool": name, "arguments": raw, **outcome})
            messages.append({"role": "tool", "tool_call_id": c.id, "content": json.dumps(outcome)})

    output = {"query": query, "status": "max_rounds_reached", "tool_calls": calls, "answer": None}
    log.info("final_response=%s", json.dumps(output))
    return output


def main():
    ap = argparse.ArgumentParser(description="Structured tool calling demo")
    ap.add_argument("query")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s",
                        handlers=[logging.StreamHandler(), logging.FileHandler("tool_calls.log")])
    logging.getLogger("httpx").setLevel(logging.WARNING)
    client, model = get_client()
    print(json.dumps(run(client, model, args.query), indent=2))


if __name__ == "__main__":
    main()
