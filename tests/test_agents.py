from datetime import date, timedelta

from agents import (
    coordination_agent,
    estimation_agent,
    planning_agent,
    quality_agent,
    risk_agent,
)
from orchestrator import run_orchestration


def sample_project():
    return {"name": "Test Project", "method": "Scrum"}


def sample_tasks():
    return [
        {"id": 1, "title": "Write tests", "owner": "Sam", "status": "To Do", "priority": "High", "story_points": 5, "due_date": (date.today() - timedelta(days=1)).isoformat(), "acceptance_criteria": "Tests pass"},
        {"id": 2, "title": "Review design", "owner": "", "status": "Done", "priority": "Low", "story_points": 2, "due_date": date.today().isoformat(), "acceptance_criteria": "Design approved"},
    ]


def test_each_specialist_agent_returns_a_recommendation():
    project, tasks = sample_project(), sample_tasks()
    for agent in [planning_agent, estimation_agent, risk_agent, coordination_agent, quality_agent]:
        result = agent(project, tasks)
        assert result["agent"]
        assert result["recommendation"]
        assert result["priority"] in ["High", "Medium", "Low"]


def test_risk_agent_flags_overdue_open_work():
    result = risk_agent(sample_project(), sample_tasks())
    assert result["priority"] == "High"
    assert "overdue" in result["recommendation"]


def test_orchestrator_collects_all_five_agents():
    results = run_orchestration(sample_project(), sample_tasks(), 3)
    assert len(results) == 5
    assert all(item["status"] == "Pending review" for item in results)
    assert all(item["autonomy_level"] == 3 for item in results)
