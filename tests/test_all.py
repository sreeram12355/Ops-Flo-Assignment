"""Offline tests: a fake client stands in for the LLM."""
import sqlite3
from types import SimpleNamespace as NS

import pytest

from task1_maintenance_agent.agent import process
from task5_tool_calling.app import execute, run


class Fake:
    def __init__(self, *messages):
        queue = list(messages)
        self.chat = NS(completions=NS(create=lambda **_: NS(choices=[NS(message=queue.pop(0))])))


def say(text):
    return NS(content=text, tool_calls=None)


def call(name, args):
    return NS(content=None, tool_calls=[NS(id="1", function=NS(name=name, arguments=args))])


def test_classifies_and_stores(tmp_path):
    db = str(tmp_path / "t.db")
    out = process(Fake(say('```json\n{"category":"Mechanical","priority":"High","reason":"Seized"}\n```')),
                  "m", "Pump seized", db)
    assert out["category"] == "Mechanical" and not out["needs_review"]
    with sqlite3.connect(db) as c:
        assert c.execute("SELECT priority FROM complaints").fetchone() == ("High",)


def test_invalid_output_falls_back(tmp_path):
    bad = say('{"category":"Hydraulic","priority":"High","reason":"x"}')
    out = process(Fake(bad, bad), "m", "Something odd", str(tmp_path / "t.db"))
    assert out["category"] == "Unknown" and out["needs_review"]


def test_empty_complaint_rejected(tmp_path):
    with pytest.raises(ValueError):
        process(Fake(), "m", "  ", str(tmp_path / "t.db"))


@pytest.mark.parametrize("args", [
    '{"hours":"4","cost_per_hour":10}', '{"hours":-1,"cost_per_hour":10}',
    '{"hours":4}', '{"hours":4,"cost_per_hour":10,"x":1}', 'not json'])
def test_bad_arguments_rejected(args):
    assert execute("calculate_downtime", args)["ok"] is False


def test_unknown_tool():
    assert execute("delete_database", "{}")["ok"] is False


def test_tool_loop():
    out = run(Fake(call("calculate_downtime", '{"hours":4,"cost_per_hour":2500}'), say("Cost: 10000")),
              "m", "4 hours at 2500")
    assert out["tool_calls"][0]["result"] == {"downtime_cost": 10000.0}
    assert out["status"] == "completed"
