from datetime import date, timedelta

from agents import (
    coordination_agent,
    estimation_agent,
    planning_agent,
    quality_agent,
    risk_agent,
)
from orchestrator import run_orchestration


def make_task(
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


def test_scenario_unassigned_task_is_flagged_for_planning():
    tasks = [make_task(1, "Prepare API tests", owner="")]
    result = planning_agent({}, tasks)
    assert "Prepare API tests" in result["recommendation"]
    assert result["priority"] == "Medium"


def test_scenario_overdue_work_is_flagged_as_high_risk():
    tasks = [make_task(1, "Fix payment bug", due_in_days=-2, priority="High")]
    result = risk_agent({}, tasks)
    assert "overdue" in result["recommendation"]
    assert result["priority"] == "High"


def test_scenario_high_work_in_progress_triggers_coordination_review():
    tasks = [
        make_task(i, f"Task {i}", status="In Progress")
        for i in range(1, 5)
    ]
    result = coordination_agent({}, tasks)
    assert "4 tasks are in progress" in result["recommendation"]
    assert result["priority"] == "Medium"


def test_scenario_completed_task_without_acceptance_evidence_is_flagged():
    tasks = [
        make_task(1, "Release checkout", status="Done", acceptance="")
    ]
    result = quality_agent({}, tasks)
    assert "no recorded acceptance criteria" in result["recommendation"]
    assert result["priority"] == "Medium"


def test_scenario_estimation_counts_only_unfinished_work():
    tasks = [
        make_task(1, "Build catalogue", points=8),
        make_task(2, "Write API tests", points=5),
        make_task(3, "Review requirements", points=3, status="Done"),
    ]
    result = estimation_agent({}, tasks)
    assert "13 story points across 2 unfinished tasks" in result["recommendation"]


def test_scenario_orchestrator_returns_five_recommendations():
    tasks = [make_task(1, "Prepare release")]
    results = run_orchestration({"name": "Scenario project"}, tasks, 3)
    assert len(results) == 5
    assert {item["agent"] for item in results} == {
        "Planning Agent",
        "Estimation Agent",
        "Risk Agent",
        "Coordination Agent",
        "Quality Agent",
    }
