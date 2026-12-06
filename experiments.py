from __future__ import annotations

import json
import time
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from agents import AGENTS


def task(
    task_id: int,
    title: str,
    *,
    owner: str = "Alex",
    status: str = "To Do",
    priority: str = "Medium",
    points: int = 3,
    due_in_days: int = 7,
    acceptance: str = "Evidence recorded",
) -> dict:
    return {
        "id": task_id,
        "title": title,
        "owner": owner,
        "status": status,
        "priority": priority,
        "story_points": points,
        "due_date": (date.today() + timedelta(days=due_in_days)).isoformat(),
        "acceptance_criteria": acceptance,
    }


SCENARIOS = [
    {
        "name": "Unassigned work",
        "description": "An open task has no owner.",
        "tasks": [task(1, "Prepare API tests", owner="")],
        "target_agent": "Planning Agent",
        "expected_text": "Prepare API tests",
        "expected_priority": "Medium",
    },
    {
        "name": "Overdue high-priority work",
        "description": "An unfinished high-priority task is past its due date.",
        "tasks": [task(1, "Fix payment bug", priority="High", due_in_days=-2)],
        "target_agent": "Risk Agent",
        "expected_text": "overdue",
        "expected_priority": "High",
    },
    {
        "name": "High work in progress",
        "description": "Four tasks are currently in progress.",
        "tasks": [
            task(i, f"Active task {i}", status="In Progress")
            for i in range(1, 5)
        ],
        "target_agent": "Coordination Agent",
        "expected_text": "4 tasks are in progress",
        "expected_priority": "Medium",
    },
    {
        "name": "Missing acceptance evidence",
        "description": "A completed task has no acceptance criteria recorded.",
        "tasks": [task(1, "Release checkout", status="Done", acceptance="")],
        "target_agent": "Quality Agent",
        "expected_text": "no recorded acceptance criteria",
        "expected_priority": "Medium",
    },
    {
        "name": "Unfinished effort calculation",
        "description": "Completed work should not be included in remaining story points.",
        "tasks": [
            task(1, "Build catalogue", points=8),
            task(2, "Write API tests", points=5),
            task(3, "Review requirements", points=3, status="Done"),
        ],
        "target_agent": "Estimation Agent",
        "expected_text": "13 story points across 2 unfinished tasks",
        "expected_priority": "Medium",
    },
]


def run_experiments() -> tuple[pd.DataFrame, dict]:
    project = {"name": "Agentic SPM evaluation", "method": "Scrum"}
    rows = []
    total_started = time.perf_counter()

    for scenario in SCENARIOS:
        scenario_started = time.perf_counter()
        outputs = {
            result["agent"]: result
            for result in (agent(project, scenario["tasks"]) for agent in AGENTS)
        }
        elapsed_ms = (time.perf_counter() - scenario_started) * 1000
        target = outputs[scenario["target_agent"]]
        passed = (
            scenario["expected_text"].lower() in target["recommendation"].lower()
            and target["priority"] == scenario["expected_priority"]
        )

        for agent_name, output in outputs.items():
            is_target = agent_name == scenario["target_agent"]
            rows.append(
                {
                    "scenario": scenario["name"],
                    "description": scenario["description"],
                    "agent": agent_name,
                    "is_target_agent": is_target,
                    "priority": output["priority"],
                    "recommendation": output["recommendation"],
                    "target_check_passed": passed if is_target else None,
                    "scenario_runtime_ms": round(elapsed_ms, 4),
                }
            )

    total_runtime_ms = (time.perf_counter() - total_started) * 1000
    frame = pd.DataFrame(rows)
    checks = frame[frame["is_target_agent"]]
    summary = {
        "evaluation_type": "Synthetic, rule-based scenario evaluation",
        "scenario_count": len(SCENARIOS),
        "agent_invocations": len(rows),
        "targeted_rule_checks": int(len(checks)),
        "targeted_rule_checks_passed": int(checks["target_check_passed"].sum()),
        "targeted_rule_check_rate_percent": round(
            float(checks["target_check_passed"].mean() * 100), 2
        ),
        "total_runtime_ms": round(total_runtime_ms, 4),
        "mean_scenario_runtime_ms": round(
            float(checks["scenario_runtime_ms"].mean()), 4
        ),
        "limitations": [
            "Scenarios are synthetic and manually defined.",
            "Checks verify expected rule-trigger behaviour, not human-rated recommendation quality.",
            "Runtime is a local prototype measurement and is not a production performance benchmark.",
            "Agents use deterministic rule-based logic, not a trained language model.",
        ],
    }
    return frame, summary


if __name__ == "__main__":
    output_dir = Path("results")
    output_dir.mkdir(exist_ok=True)
    results, summary = run_experiments()
    results.to_csv(output_dir / "scenario_results.csv", index=False)
    (output_dir / "scenario_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    print(f"Detailed results saved to: {output_dir / 'scenario_results.csv'}")
