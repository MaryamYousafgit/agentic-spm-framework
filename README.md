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

The prototype operationalizes the paper's proposed concepts: role-specialized agents, orchestration, shared project context, autonomy levels, human oversight, and delivery monitoring.

## Scenario evaluation

Run the repeatable synthetic scenario evaluation from the project root:

```powershell
python experiments.py
```

The script executes all five specialist agents against five defined project scenarios and writes:

- `results/scenario_results.csv` — agent outputs and scenario-level measurements.
- `results/scenario_summary.json` — summary of targeted rule checks and local runtime.

The current evaluation contains 5 targeted rule checks across 25 agent invocations. These checks test whether predefined conditions trigger the expected rule-based recommendation. They do not measure human-rated usefulness, compare against a production AI system, or establish general real-world accuracy. Runtime is a local measurement and should not be treated as a production benchmark.

Run automated tests with:

```powershell
python -m pytest -q
```

All claims in the accompanying paper should distinguish synthetic scenario checks from user studies or real-world deployment evidence.
