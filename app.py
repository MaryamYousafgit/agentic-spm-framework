from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

from orchestrator import AUTONOMY_LEVELS, run_orchestration

st.set_page_config(page_title="Agentic SPM", page_icon="🧭", layout="wide")


def sample_tasks() -> list[dict]:
    today = date.today()
    return [
        {"id": 1, "title": "Gather MVP requirements", "owner": "Ayesha", "status": "Done", "priority": "High", "story_points": 3, "due_date": (today - timedelta(days=2)).isoformat(), "acceptance_criteria": "Approved requirements document"},
        {"id": 2, "title": "Design checkout flow", "owner": "Hamza", "status": "In Progress", "priority": "High", "story_points": 5, "due_date": (today + timedelta(days=1)).isoformat(), "acceptance_criteria": "Reviewed wireframes"},
        {"id": 3, "title": "Implement product catalogue", "owner": "Sara", "status": "To Do", "priority": "Medium", "story_points": 8, "due_date": (today + timedelta(days=5)).isoformat(), "acceptance_criteria": "Catalogue loads and filters products"},
        {"id": 4, "title": "Prepare API test cases", "owner": "", "status": "To Do", "priority": "High", "story_points": 3, "due_date": (today + timedelta(days=3)).isoformat(), "acceptance_criteria": "Test cases reviewed"},
        {"id": 5, "title": "Run usability review", "owner": "Ayesha", "status": "To Do", "priority": "Low", "story_points": 2, "due_date": (today + timedelta(days=8)).isoformat(), "acceptance_criteria": "Feedback summary recorded"},
    ]


if "tasks" not in st.session_state:
    st.session_state.tasks = sample_tasks()
if "project" not in st.session_state:
    st.session_state.project = {"name": "QuickCart MVP", "method": "Scrum", "manager": "Project Manager", "goal": "Deliver a minimum viable online shopping experience"}
if "recommendations" not in st.session_state:
    st.session_state.recommendations = []
if "latest_run_id" not in st.session_state:
    st.session_state.latest_run_id = None
if "activity" not in st.session_state:
    st.session_state.activity = []
if "autonomy" not in st.session_state:
    st.session_state.autonomy = 3

project = st.session_state.project
tasks = st.session_state.tasks

with st.sidebar:
    st.title("🧭 Agentic SPM")
    st.caption("Multi-agent project management demonstrator")
    page = st.radio("Workspace", ["Overview", "Task board", "Agent workspace", "Approvals & governance", "Analytics", "About the framework"])
    st.divider()
    st.caption("DEMO PROJECT")
    st.markdown(f"**{project['name']}**")
    st.caption(f"{project['method']} delivery")
    st.caption("Academic proof-of-concept · Rule-based agents")

st.title(page)

if page == "Overview":
    st.write("A shared workspace where specialist agents review the same project context and send recommendations to a central orchestrator.")
    total = len(tasks)
    done = sum(t["status"] == "Done" for t in tasks)
    active = sum(t["status"] == "In Progress" for t in tasks)
    high_risk = sum(t["status"] != "Done" and t["priority"] == "High" for t in tasks)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total tasks", total)
    c2.metric("Completed", done, f"{done / total:.0%} of backlog" if total else "—")
    c3.metric("In progress", active)
    c4.metric("Open high-priority", high_risk)
    st.subheader("Project snapshot")
    st.info(f"**Goal:** {project['goal']}\n\n**Delivery approach:** {project['method']}\n\n**Current autonomy:** Level {st.session_state.autonomy} — {AUTONOMY_LEVELS[st.session_state.autonomy]}")
    left, right = st.columns(2)
    with left:
        st.subheader("Task status")
        counts = pd.DataFrame([{"Status": s, "Tasks": sum(t["status"] == s for t in tasks)} for s in ["To Do", "In Progress", "Done"]])
        st.plotly_chart(px.pie(counts, names="Status", values="Tasks", hole=0.55), use_container_width=True)
    with right:
        st.subheader("Priority overview")
        priorities = pd.DataFrame([{"Priority": p, "Tasks": sum(t["priority"] == p and t["status"] != "Done" for t in tasks)} for p in ["High", "Medium", "Low"]])
        st.plotly_chart(px.bar(priorities, x="Priority", y="Tasks", text="Tasks"), use_container_width=True)
    st.subheader("Latest agent activity")
    if st.session_state.recommendations:
        for rec in st.session_state.recommendations[-3:][::-1]:
            st.write(f"**{rec['agent']} · {rec['priority']} priority** — {rec['recommendation']}")
    else:
        st.caption("No agent run yet. Open Agent workspace and run the orchestrator.")

elif page == "Task board":
    st.write("Add work items and update their status. Agents use this shared task list as their project context.")
    with st.form("add_task", clear_on_submit=True):
        a, b = st.columns(2)
        title = a.text_input("Task title")
        owner = b.text_input("Owner (optional)")
        c, d, e = st.columns(3)
        status = c.selectbox("Status", ["To Do", "In Progress", "Done"])
        priority = d.selectbox("Priority", ["High", "Medium", "Low"])
        points = e.number_input("Story points", min_value=1, max_value=21, value=3)
        due = st.date_input("Due date", value=date.today() + timedelta(days=7))
        criteria = st.text_input("Acceptance criteria (optional)")
        submitted = st.form_submit_button("Add task", type="primary")
        if submitted:
            if title.strip():
                new_id = max([t["id"] for t in tasks], default=0) + 1
                tasks.append({"id": new_id, "title": title.strip(), "owner": owner.strip(), "status": status, "priority": priority, "story_points": int(points), "due_date": due.isoformat(), "acceptance_criteria": criteria.strip()})
                st.session_state.activity.append(f"Added task: {title.strip()}")
                st.success("Task added to the shared project backlog.")
                st.rerun()
            else:
                st.warning("Please enter a task title.")
    st.subheader("Current backlog")
    df = pd.DataFrame(tasks)
    edited = st.data_editor(df, use_container_width=True, hide_index=True, num_rows="dynamic", key="task_editor", column_config={"id": st.column_config.NumberColumn(disabled=True), "status": st.column_config.SelectboxColumn(options=["To Do", "In Progress", "Done"]), "priority": st.column_config.SelectboxColumn(options=["High", "Medium", "Low"]), "due_date": st.column_config.DateColumn(format="YYYY-MM-DD")})
    if st.button("Save task changes", type="primary"):
        records = edited.to_dict("records")
        for item in records:
            if isinstance(item.get("due_date"), date):
                item["due_date"] = item["due_date"].isoformat()
        st.session_state.tasks = records
        st.session_state.activity.append("Updated task board")
        st.success("Task board updated. Agents will use the latest values on their next run.")

elif page == "Agent workspace":
    st.write("Run the specialist agents together. The orchestrator gives each agent the same project snapshot and collects their recommendations.")
    st.subheader("Orchestration settings")
    st.select_slider("Autonomy level", options=[1, 2, 3, 4, 5], value=st.session_state.autonomy, key="autonomy_slider")
    st.caption(AUTONOMY_LEVELS[st.session_state.autonomy_slider])
    if st.button("Run all agents", type="primary", use_container_width=True):
        st.session_state.autonomy = st.session_state.autonomy_slider
        new_results = run_orchestration(project, tasks, st.session_state.autonomy)
        run_id = new_results[0]["id"] if new_results else None
        for rec in new_results:
            rec["run_id"] = run_id
        st.session_state.latest_run_id = run_id
        st.session_state.recommendations.extend(new_results)
        st.session_state.activity.append(f"Orchestrator ran {len(new_results)} agents at autonomy level {st.session_state.autonomy}")
        st.success(f"Orchestration complete: {len(new_results)} specialist agents returned recommendations.")
    latest_recommendations = [r for r in st.session_state.recommendations if r.get("run_id") == st.session_state.latest_run_id]
    if latest_recommendations:
        st.subheader("Latest agent recommendations")
        st.caption(f"Showing {len(latest_recommendations)} recommendations from the latest run. Earlier runs remain in the record.")
        for rec in latest_recommendations[::-1]:
            with st.container(border=True):
                a, b = st.columns([3, 1])
                a.markdown(f"**{rec['agent']}** · {rec['type']}")
                b.caption(f"{rec['priority']} priority")
                st.write(rec["recommendation"])
                st.caption(f"Status: {rec['status']} · Run at autonomy level {rec['autonomy_level']}")
    else:
        st.info("Run all agents to see planning, estimation, risk, coordination and quality recommendations.")

elif page == "Approvals & governance":
    st.write("Human oversight keeps important project decisions reviewable. This prototype records approval decisions; it does not silently change project plans.")
    pending = [r for r in st.session_state.recommendations if r["status"] == "Pending review" and r.get("run_id") == st.session_state.latest_run_id]
    st.metric("Recommendations awaiting review", len(pending))
    if not pending:
        st.info("No recommendations are waiting for approval. Run the agents at autonomy level 3 or higher.")
    for rec in pending:
        with st.container(border=True):
            st.markdown(f"**{rec['agent']}** · {rec['priority']} priority")
            st.write(rec["recommendation"])
            c1, c2 = st.columns(2)
            if c1.button("Approve recommendation", key=f"approve_{rec['id']}"):
                rec["status"] = "Approved by human"
                st.session_state.activity.append(f"Approved: {rec['agent']} recommendation")
                st.rerun()
            if c2.button("Reject recommendation", key=f"reject_{rec['id']}"):
                rec["status"] = "Rejected by human"
                st.session_state.activity.append(f"Rejected: {rec['agent']} recommendation")
                st.rerun()
    st.subheader("Decision history")
    decisions = [r for r in st.session_state.recommendations if r["status"] in ["Approved by human", "Rejected by human"]]
    if decisions:
        st.dataframe(pd.DataFrame([{ "Agent": r["agent"], "Recommendation": r["recommendation"], "Decision": r["status"], "Time": r["created_at"]} for r in decisions]), use_container_width=True, hide_index=True)
    else:
        st.caption("Approved and rejected decisions will appear here.")

elif page == "Analytics":
    st.write("A simple view of delivery progress and the recommendations produced during prototype runs.")
    df = pd.DataFrame(tasks)
    if not df.empty:
        df["Due date"] = pd.to_datetime(df["due_date"])
        st.subheader("Work by owner")
        owner_df = df.assign(owner=df["owner"].replace("", "Unassigned")).groupby("owner", as_index=False).size().rename(columns={"owner": "Owner", "size": "Tasks"})
        st.plotly_chart(px.bar(owner_df, x="Owner", y="Tasks", text="Tasks"), use_container_width=True)
        st.subheader("Upcoming deadlines")
        st.dataframe(df[["title", "owner", "status", "priority", "Due date"]].sort_values("Due date"), use_container_width=True, hide_index=True)
    st.subheader("Agent recommendation mix")
    if st.session_state.recommendations:
        rec_df = pd.DataFrame(st.session_state.recommendations)
        mix = rec_df.groupby(["agent", "priority"], as_index=False).size()
        st.plotly_chart(px.bar(mix, x="agent", y="size", color="priority", barmode="stack", labels={"agent": "Agent", "size": "Recommendations", "priority": "Priority"}), use_container_width=True)
    else:
        st.caption("Run the agents to populate recommendation analytics.")

else:
    st.write("## Research-to-prototype mapping")
    st.markdown("""
    | Research concept | Prototype implementation |
    |---|---|
    | Multi-agent system | Separate planning, estimation, risk, coordination and quality agents |
    | Orchestration | One controller runs agents against shared project data |
    | Shared project context | Common project and task records |
    | Autonomy levels | Five selectable levels with different review expectations |
    | Human-in-the-loop | Approval and rejection workflow with decision history |
    | Agile and hybrid delivery | Project method setting and task-based workflow |
    | Monitoring | Dashboard, task status, deadlines and recommendation charts |
    """)
    st.warning("Academic honesty: this version uses transparent rule-based logic. It is a working orchestration prototype, not evidence of a trained AI model or a production deployment.")
    st.subheader("Project settings")
    with st.form("project_settings"):
        name = st.text_input("Project name", value=project["name"])
        method = st.selectbox("Delivery approach", ["Scrum", "Kanban", "Hybrid"], index=["Scrum", "Kanban", "Hybrid"].index(project["method"]))
        manager = st.text_input("Project manager role", value=project["manager"])
        goal = st.text_area("Project goal", value=project["goal"])
        if st.form_submit_button("Save project settings"):
            st.session_state.project = {"name": name, "method": method, "manager": manager, "goal": goal}
            st.success("Project settings saved.")
            st.rerun()
    st.subheader("Activity log")
    if st.session_state.activity:
        for item in reversed(st.session_state.activity[-15:]):
            st.write(f"• {item}")
    else:
        st.caption("Project activity will appear here.")

st.divider()
st.caption("Agentic SPM · Academic prototype · Recommendations support human project managers; they do not replace them.")
