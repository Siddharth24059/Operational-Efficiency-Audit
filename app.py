import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="Operational Efficiency Audit | Pro", page_icon="📈", layout="wide")
DATA_PATH = Path(__file__).parent / "data" / "operations_data.csv"

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {background: #f4f7fb; border: 1px solid #e5eaf2; padding: 14px; border-radius: 12px;}
[data-testid="stMetricLabel"] {font-weight: 600;}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    d = pd.read_csv(DATA_PATH, parse_dates=["date"])
    d["month"] = d["date"].dt.to_period("M").astype(str)
    d["delay_rate_pct"] = d["delayed_tasks"] / d["tasks_completed"] * 100
    d["cost_per_task"] = d["operational_cost"] / d["tasks_completed"]
    d["tasks_per_hour"] = d["tasks_completed"] / d["hours_worked"]
    return d

df = load_data()
st.title("📈 Operational Efficiency Audit")
st.caption("Executive performance dashboard | Costs • Productivity • Quality • Delays")
st.info("Portfolio demo using synthetic sample data (900 records). It is not real company information.")

with st.sidebar:
    st.header("Dashboard filters")
    selected_depts = st.multiselect("Departments", sorted(df.department.unique()), default=sorted(df.department.unique()))
    start_date, end_date = st.date_input("Date range", (df.date.min().date(), df.date.max().date()),
                                         min_value=df.date.min().date(), max_value=df.date.max().date())
    st.divider()
    st.caption("Targets used for this demo")
    target_delay = st.slider("Maximum delay rate (%)", 1, 30, 12)
    target_quality = st.slider("Minimum quality score", 50, 100, 85)
    target_util = st.slider("Target utilization (%)", 50, 100, 80)

f = df[df.department.isin(selected_depts)].copy()
f = f[(f.date.dt.date >= start_date) & (f.date.dt.date <= end_date)]
if f.empty:
    st.warning("No records match these filters. Change the department or date range.")
    st.stop()

total_cost = f.operational_cost.sum()
total_tasks = f.tasks_completed.sum()
delay_rate = f.delayed_tasks.sum()/total_tasks*100
quality = f.quality_score.mean()
productivity = f.tasks_completed.sum()/f.hours_worked.sum()
cost_task = total_cost/total_tasks
util = f.resource_utilization_pct.mean()

k = st.columns(6)
k[0].metric("Total operating cost", f"₹{total_cost:,.0f}")
k[1].metric("Tasks completed", f"{total_tasks:,.0f}")
k[2].metric("Delay rate", f"{delay_rate:.1f}%", delta=f"{delay_rate-target_delay:+.1f} pp vs target", delta_color="inverse")
k[3].metric("Quality score", f"{quality:.1f}/100", delta=f"{quality-target_quality:+.1f} vs target")
k[4].metric("Tasks / work hour", f"{productivity:.2f}")
k[5].metric("Cost / task", f"₹{cost_task:,.0f}")

tabs = st.tabs(["Executive Overview", "Department Audit", "Trends & Relationships", "Data Explorer", "Audit Findings"])

with tabs[0]:
    st.subheader("Business performance at a glance")
    a,b = st.columns(2)
    monthly = f.groupby("month",as_index=False).agg(cost=("operational_cost","sum"), tasks=("tasks_completed","sum"))
    with a:
        st.plotly_chart(px.line(monthly,x="month",y="cost",markers=True,title="Monthly operating cost",
                                labels={"month":"Month","cost":"Cost (₹)"}), use_container_width=True)
    with b:
        dept = f.groupby("department",as_index=False).agg(tasks=("tasks_completed","sum"))
        st.plotly_chart(px.bar(dept,x="department",y="tasks",title="Tasks completed by department",
                               labels={"department":"Department","tasks":"Tasks"}), use_container_width=True)
    a,b = st.columns(2)
    with a:
        st.plotly_chart(px.pie(f,names="department",values="operational_cost",hole=.55,title="Cost contribution by department"),use_container_width=True)
    with b:
        score = f.groupby("department",as_index=False).agg(quality=("quality_score","mean"), delay=("delay_rate_pct","mean"))
        fig = go.Figure()
        fig.add_trace(go.Bar(x=score.department,y=score.quality,name="Quality score"))
        fig.add_trace(go.Scatter(x=score.department,y=score.delay,name="Delay rate (%)",yaxis="y2",mode="lines+markers"))
        fig.update_layout(title="Quality and delay rate by department",yaxis=dict(title="Quality"),yaxis2=dict(title="Delay rate (%)",overlaying="y",side="right"))
        st.plotly_chart(fig,use_container_width=True)

with tabs[1]:
    st.subheader("Department-level performance audit")
    summary = f.groupby("department").agg(
        total_tasks=("tasks_completed","sum"), total_cost=("operational_cost","sum"),
        avg_processing_hours=("avg_processing_time_hours","mean"), avg_quality=("quality_score","mean"),
        delayed_tasks=("delayed_tasks","sum"), avg_utilization=("resource_utilization_pct","mean"),
        avg_satisfaction=("customer_satisfaction","mean")
    ).reset_index()
    summary["delay_rate_pct"] = summary.delayed_tasks/summary.total_tasks*100
    summary["cost_per_task"] = summary.total_cost/summary.total_tasks
    summary["status"] = summary.apply(lambda r: "Needs attention" if r.delay_rate_pct>target_delay or r.avg_quality<target_quality else "On track",axis=1)
    st.dataframe(summary.round(2),use_container_width=True,hide_index=True)
    a,b = st.columns(2)
    with a:
        st.plotly_chart(px.bar(summary.sort_values("cost_per_task",ascending=False),x="department",y="cost_per_task",
                               color="status",title="Cost per completed task",labels={"cost_per_task":"₹ per task"}),use_container_width=True)
    with b:
        st.plotly_chart(px.bar(summary,x="department",y="avg_utilization",title="Average resource utilization",
                               labels={"avg_utilization":"Utilization (%)"}),use_container_width=True)

with tabs[2]:
    st.subheader("Trends and operational relationships")
    a,b = st.columns(2)
    with a:
        st.plotly_chart(px.scatter(f,x="resource_utilization_pct",y="quality_score",color="department",
                                   size="tasks_completed",hover_data=["date","delayed_tasks"],
                                   title="Resource utilization vs quality"),use_container_width=True)
    with b:
        st.plotly_chart(px.scatter(f,x="avg_processing_time_hours",y="delay_rate_pct",color="department",
                                   size="operational_cost",hover_data=["date","tasks_completed"],
                                   title="Processing time vs delay rate"),use_container_width=True)
    trend = f.groupby("month",as_index=False).agg(delay_rate=("delay_rate_pct","mean"), quality=("quality_score","mean"), satisfaction=("customer_satisfaction","mean"))
    st.plotly_chart(px.line(trend,x="month",y=["delay_rate","quality","satisfaction"],markers=True,
                            title="Monthly service and quality indicators"),use_container_width=True)

with tabs[3]:
    st.subheader("Explore and export the data")
    st.write(f"Showing **{len(f):,}** records after filters.")
    search = st.text_input("Search record ID or department")
    view = f.copy()
    if search:
        view = view[view.record_id.str.contains(search,case=False) | view.department.str.contains(search,case=False)]
    st.dataframe(view.drop(columns=["month"]),use_container_width=True,hide_index=True)
    st.download_button("⬇ Download filtered CSV",view.drop(columns=["month"]).to_csv(index=False).encode("utf-8"),
                       "operational_audit_filtered.csv","text/csv")

with tabs[4]:
    st.subheader("Automatic audit findings")
    s = f.groupby("department").agg(cost=("operational_cost","sum"), processing=("avg_processing_time_hours","mean"),
                                   delays=("delayed_tasks","sum"), tasks=("tasks_completed","sum"),
                                   quality=("quality_score","mean"), utilization=("resource_utilization_pct","mean")).reset_index()
    s["delay_pct"] = s.delays/s.tasks*100
    worst_cost = s.loc[s.cost.idxmax()]
    worst_delay = s.loc[s.delay_pct.idxmax()]
    slowest = s.loc[s.processing.idxmax()]
    low_quality = s.loc[s.quality.idxmin()]
    findings = [
        ("Highest cost contributor", f"{worst_cost.department}: ₹{worst_cost.cost:,.0f} total operating cost."),
        ("Highest delay rate", f"{worst_delay.department}: {worst_delay.delay_pct:.1f}% delayed tasks."),
        ("Longest processing time", f"{slowest.department}: {slowest.processing:.2f} hours average."),
        ("Lowest quality score", f"{low_quality.department}: {low_quality.quality:.1f}/100 average.")
    ]
    for title, detail in findings:
        st.markdown(f"**{title}**  \n{detail}")
        st.divider()
    st.markdown("#### Suggested audit actions")
    st.markdown("""
    1. Review the workflow in the department with the highest delay rate.
    2. Investigate cost per task before approving additional operating spend.
    3. Compare staffing and workload where utilization is unusually high or low.
    4. Track quality and customer satisfaction together; improving speed alone may reduce quality.
    5. Recheck these KPIs monthly to confirm whether changes are working.
    """)
    st.caption("These are rule-based observations from the selected sample data, not proof of cause. Validate with real operational owners before taking action.")

st.divider()
st.caption("Operational Efficiency Audit | Built with Python, Pandas, Streamlit and Plotly | Synthetic portfolio dataset")