# Agentic SPM Framework

A demonstrator for an orchestrated multi-agent approach to software project management across Agile and hybrid delivery workflows.

## What it demonstrates

- A central orchestrator that delegates work to specialist project-management agents.
- Planning, effort estimation, risk detection, dependency coordination, and quality monitoring.
- Five configurable autonomy levels, from advice-only to execution of low-risk actions.
- Human review and approval for recommendations that change project plans.
- A transparent activity log and simple project analytics.

## Important scope note

This is an academic proof-of-concept. The first version uses transparent, rule-based agents and sample project data. It does not claim that the agents are production-grade autonomous AI systems. The design makes agent responsibilities, recommendations, and approval decisions visible so the framework can be evaluated and extended with language models later.

## Run locally

1. Install Python 3.12 or newer.
2. Create and activate a virtual environment.
3. Install dependencies with `pip install -r requirements.txt`.
4. Start the app with `streamlit run app.py`.

## Research connection

The prototype operationalizes the paper's proposed concepts: role-specialized agents, orchestration, shared project context, autonomy levels, human oversight, and delivery monitoring. Any reported results should come from recorded prototype runs and clearly described test scenarios.
