from __future__ import annotations

from datetime import date, timedelta
from typing import Any


def planning_agent(project: dict[str, Any], tasks: list[dict[str, Any]]) -> dict[str, Any]:
    """Suggest a practical next step based on the current task backlog."""
    open_tasks = [t for t in tasks if t["status"] != "Done"]
    unassigned = [t for t in open_tasks if not t.get("owner")]
    if unassigned:
        message = f"Assign an owner to '{unassigned[0]['title']}' before work starts."
        priority = "Medium"
    elif open_tasks:
        next_task = sorted(open_tasks, key=lambda t: (t["priority"] != "High", t["due_date"]))[0]
        message = f"Prioritize '{next_task['title']}' and confirm its dependencies are clear."
        priority = "High" if next_task["priority"] == "High" else "Medium"
    else:
        message = "The backlog is complete. Review outcomes and prepare the next iteration."
        priority = "Low"
    return {"agent": "Planning Agent", "type": "Plan", "priority": priority, "recommendation": message}


def estimation_agent(project: dict[str, Any], tasks: list[dict[str, Any]]) -> dict[str, Any]:
    remaining = [t for t in tasks if t["status"] != "Done"]
    points = sum(int(t.get("story_points", 0)) for t in remaining)
    message = f"There are {points} story points across {len(remaining)} unfinished tasks. Review estimates for high-priority work before committing to the next sprint."
    return {"agent": "Estimation Agent", "type": "Estimate", "priority": "Medium", "recommendation": message}


def risk_agent(project: dict[str, Any], tasks: list[dict[str, Any]]) -> dict[str, Any]:
    today = date.today()
    overdue = [t for t in tasks if t["status"] != "Done" and date.fromisoformat(t["due_date"]) < today]
    high = [t for t in tasks if t["status"] != "Done" and t["priority"] == "High"]
    if overdue:
        names = ", ".join(t["title"] for t in overdue[:3])
        message = f"{len(overdue)} unfinished task(s) are overdue: {names}. Re-plan dates and discuss blockers."
        priority = "High"
    elif len(high) >= 2:
        message = f"{len(high)} high-priority tasks remain open. Check team capacity and possible schedule pressure."
        priority = "Medium"
    else:
        message = "No overdue tasks detected. Continue checking blockers and deadline changes."
        priority = "Low"
    return {"agent": "Risk Agent", "type": "Risk", "priority": priority, "recommendation": message}


def coordination_agent(project: dict[str, Any], tasks: list[dict[str, Any]]) -> dict[str, Any]:
    active = [t for t in tasks if t["status"] == "In Progress"]
    if len(active) > 3:
        message = f"{len(active)} tasks are in progress. Review work in progress to reduce context switching."
        priority = "Medium"
    else:
        message = f"There are {len(active)} active tasks. Hold a short dependency check before moving more work into progress."
        priority = "Low"
    return {"agent": "Coordination Agent", "type": "Coordination", "priority": priority, "recommendation": message}


def quality_agent(project: dict[str, Any], tasks: list[dict[str, Any]]) -> dict[str, Any]:
    done = [t for t in tasks if t["status"] == "Done"]
    missing = [t for t in done if not t.get("acceptance_criteria")]
    if missing:
        message = f"{len(missing)} completed task(s) have no recorded acceptance criteria. Add evidence before closing the iteration."
        priority = "Medium"
    else:
        message = f"{len(done)} task(s) are marked done. Confirm each has acceptance evidence and a review outcome."
        priority = "Low"
    return {"agent": "Quality Agent", "type": "Quality", "priority": priority, "recommendation": message}


AGENTS = [planning_agent, estimation_agent, risk_agent, coordination_agent, quality_agent]
