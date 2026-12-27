# Expected outputs (illustrative)

These show the intended shape and behaviour. They are NOT captured from a live model.
Replace them with real output from your own run before submitting.

## Task 1
| Complaint | category | priority |
|---|---|---|
| Motor trips breaker, burning smell | Electrical | High |
| Gearbox grinding and vibrating | Mechanical | Medium |
| Transmitter reads -40 C | Sensor | Medium or High |
| "Something feels off" | Unknown | Low or Medium |
| Dim indicator lamp | Electrical | Low |

```json
{"id": 1, "complaint": "...", "category": "Electrical", "priority": "High",
 "reason": "Breaker trips with burning smell.", "needs_review": false}
```

## Task 5
| Query | Tool | Arguments | Result |
|---|---|---|---|
| 6.5 h at 12000 | calculate_downtime | {"hours": 6.5, "cost_per_hour": 12000} | 78000 |
| Parts 8500, labour 3200 | estimate_repair_cost | {"parts_cost": 8500, "labor_cost": 3200} | 11700 |
| Pump report | generate_summary | {"report_text": "..."} | first two sentences |
| "How long was the machine down?" | none | - | asks for details |
