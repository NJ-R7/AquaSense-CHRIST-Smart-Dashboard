import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import timedelta


st.set_page_config(
    page_title="AquaSense | CHRIST University Smart Water Telemetry",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    /* Global Typography */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Hero Banner */
    .hero-card {
        background: linear-gradient(120deg, #091E3A 0%, #0F4C81 55%, #136F8A 100%);
        padding: 1.65rem 2.1rem;
        border-radius: 16px;
        color: #FFFFFF;
        margin-bottom: 1.3rem;
        box-shadow: 0 10px 25px -5px rgba(15, 76, 129, 0.28);
        display: flex;
        justify-content: space-between;
        align-items: center;
        border: 1px solid rgba(255, 255, 255, 0.12);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.16);
        padding: 0.26rem 0.75rem;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: #A5F3FC;
        margin-bottom: 0.45rem;
    }
    .hero-card h1 {
        margin: 0;
        font-size: 1.8rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        color: #FFFFFF;
    }
    .hero-card p {
        margin: 0.35rem 0 0 0;
        color: #CBD5E1;
        font-size: 0.93rem;
    }
    .hero-status-pill {
        background: rgba(16, 185, 129, 0.18);
        border: 1px solid rgba(52, 211, 153, 0.45);
        color: #6EE7B7;
        padding: 0.55rem 1rem;
        border-radius: 12px;
        font-size: 0.82rem;
        font-weight: 600;
        text-align: right;
        white-space: nowrap;
    }

    /* Elevated KPI Metric Cards */
    div[data-testid="metric-container"] {
        border: 1px solid rgba(148, 163, 184, 0.25);
        border-top: 4px solid #0F4C81;
        padding: 1.05rem 1.2rem;
        border-radius: 14px;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.06);
        transition: transform 0.18s ease, box-shadow 0.18s ease;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.12);
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.8rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        opacity: 0.8;
    }
    div[data-testid="stMetricValue"] {
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.5rem;
        font-weight: 700;
        letter-spacing: -0.03em;
    }

    /* Alert & Healthy Status Banners */
    .alert-banner {
        background: linear-gradient(90deg, #FEF2F2 0%, #FFF5F5 100%);
        border: 1px solid #FECACA;
        border-left: 5px solid #DC2626;
        padding: 0.95rem 1.25rem;
        border-radius: 12px;
        color: #7F1D1D;
        font-size: 0.92rem;
        margin-bottom: 1.2rem;
    }
    .healthy-banner {
        background: linear-gradient(90deg, #F0FDF4 0%, #F7FEE7 100%);
        border: 1px solid #BBF7D0;
        border-left: 5px solid #16A34A;
        padding: 0.95rem 1.25rem;
        border-radius: 12px;
        color: #14532D;
        font-size: 0.92rem;
        margin-bottom: 1.2rem;
    }

    /* Pill-Style Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        padding: 6px;
        border-radius: 12px;
        background-color: rgba(148, 163, 184, 0.15);
    }
    .stTabs [data-baseweb="tab"] {
        height: 42px;
        border-radius: 9px;
        padding: 0 18px;
        font-weight: 600;
        font-size: 0.9rem;
    }
    .stTabs [aria-selected="true"] {
        background-color: #0F4C81 !important;
        color: #FFFFFF !important;
        box-shadow: 0 2px 8px rgba(15, 76, 129, 0.3);
    }
</style>
""", unsafe_allow_html=True)

BRAND_PALETTE = ["#0F4C81", "#00A896", "#3B82F6", "#F59E0B", "#6366F1"]

def style_plotly(fig, height=400):
    fig.update_layout(
        font=dict(family="Plus Jakarta Sans, sans-serif", size=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=12, r=12, t=28, b=12),
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="rgba(148, 163, 184, 0.2)", zeroline=False)
    )
    return fig


@st.cache_data
def load_base_data():
    df = pd.read_csv("AquaSense_Water_Consumption.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    return df

df_full = load_base_data().copy()
df_full["Date"] = pd.to_datetime(df_full["Date"])
df_full["Available_Tank_Litres"] = (df_full["Tank_Capacity_Litres"] * (df_full["Tank_Level_Percent"] / 100.0)).round(1)
df_full["Empty_Tank_Space_Litres"] = (df_full["Tank_Capacity_Litres"] - df_full["Available_Tank_Litres"]).round(1)
df_full["Week_Start"] = df_full["Date"].dt.to_period("W").apply(lambda r: r.start_time)


with st.sidebar:
    st.markdown("### 💧 AquaSense OS")
    st.caption("CHRIST University Smart Campus Grid")

    st.divider()
    st.markdown("#### 🔎 Search & Filter Data")

    search_query = st.text_input(
        "Quick Search",
        placeholder="e.g., Science, Leak, High, Block 3..."
    ).strip().lower()

    selected_blocks = st.multiselect(
        "Select Buildings / Blocks",
        options=df_full["Block"].unique(),
        default=df_full["Block"].unique()
    )

    min_date, max_date = df_full["Date"].min().date(), df_full["Date"].max().date()
    time_preset = st.selectbox(
        "Monitoring Window",
        ["All Recorded Days (90 Days)", "Last 7 Days (1 Week)", "Last 30 Days (1 Month)", "Custom Date Range"]
    )

    if time_preset == "Last 7 Days (1 Week)":
        date_range = (max_date - timedelta(days=6), max_date)
    elif time_preset == "Last 30 Days (1 Month)":
        date_range = (max_date - timedelta(days=29), max_date)
    elif time_preset == "Custom Date Range":
        date_range = st.date_input(
            "Select Custom Dates",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )
    else:
        date_range = (min_date, max_date)

    leak_filter = st.selectbox("Leak Status", ["All Records", "Possible Leak", "Normal"])
    day_filter = st.radio("Schedule Type", ["All", "Weekday", "Weekend"], horizontal=True)

    st.divider()
    st.markdown("#### ⚙️ Campus Threshold Settings")
    low_tank_threshold = st.slider(
        "Low-Tank Warning Alert (%)",
        min_value=30,
        max_value=80,
        value=65,
        step=5,
        help="Tanks falling below this fill percentage are flagged for refill."
    )
    tariff_per_kl = st.number_input(
        "Water Tariff (₹ per KL)",
        min_value=20,
        max_value=250,
        value=80,
        step=10,
        help="Institutional water rate per 1,000 Litres (1 KL)."
    )


filtered_df = df_full[df_full["Block"].isin(selected_blocks)].copy()
filtered_df["Date"] = pd.to_datetime(filtered_df["Date"])

if len(date_range) == 2:
    filtered_df = filtered_df[
        (filtered_df["Date"].dt.date >= date_range[0]) &
        (filtered_df["Date"].dt.date <= date_range[1])
    ]
if leak_filter != "All Records":
    filtered_df = filtered_df[filtered_df["Estimated_Leak_Status"] == leak_filter]
if day_filter != "All":
    filtered_df = filtered_df[filtered_df["Day_Type"] == day_filter]

if search_query:
    mask = (
        filtered_df["Block"].str.lower().str.contains(search_query, na=False) |
        filtered_df["Building_Type"].str.lower().str.contains(search_query, na=False) |
        filtered_df["Estimated_Leak_Status"].str.lower().str.contains(search_query, na=False) |
        filtered_df["Water_Usage_Category"].str.lower().str.contains(search_query, na=False) |
        filtered_df["Day_Type"].str.lower().str.contains(search_query, na=False) |
        filtered_df["Date"].dt.strftime("%Y-%m-%d").str.contains(search_query, na=False)
    )
    filtered_df = filtered_df[mask]


st.markdown(f"""
<div class="hero-card">
    <div>
        <div class="hero-badge">CHRIST University • Smart Campus Sustainability Grid</div>
        <h1>💧 AquaSense Water Telemetry Hub</h1>
        <p>5-Building Consumption Analytics • Main Tank Capacity & Balance • Automated Leak Diagnostics</p>
    </div>
    <div class="hero-status-pill">
        ● 5/5 Smart Meters Operational<br>
        <span style="font-size:0.75rem;color:#A7F3D0;">Latest Reading: {df_full['Date'].max().strftime('%d %b %Y')}</span>
    </div>
</div>
""", unsafe_allow_html=True)

if filtered_df.empty:
    st.warning("No records match your current search or filter criteria. Clear the search box or adjust filters.")
    st.stop()

# Core KPI Calculations
total_litres = filtered_df["Water_Consumption_Litres"].sum()
total_kl = total_litres / 1000.0
avg_daily_building = filtered_df["Water_Consumption_Litres"].mean()
avg_weekly_campus = filtered_df.groupby("Week_Start")["Water_Consumption_Litres"].sum().mean()

# Highest Water-Consuming Building
block_totals = filtered_df.groupby(["Block", "Building_Type"])["Water_Consumption_Litres"].sum().reset_index()
top_building = block_totals.sort_values("Water_Consumption_Litres", ascending=False).iloc[0]
top_share_pct = (top_building["Water_Consumption_Litres"] / total_litres) * 100

# Leaks & Excess Loss
leak_events = filtered_df[filtered_df["Estimated_Leak_Status"] == "Possible Leak"]
leak_count = len(leak_events)
est_excess_litres = max(0, (leak_events["Water_Consumption_Litres"] - 9500).sum()) if leak_count > 0 else 0

# Latest Tank Balance
latest_dt = filtered_df["Date"].max()
latest_tanks = filtered_df[filtered_df["Date"] == latest_dt]
curr_avail_l = latest_tanks["Available_Tank_Litres"].sum()
curr_cap_l = latest_tanks["Tank_Capacity_Litres"].sum()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Water Used", f"{total_litres:,.0f} L", f"{total_kl:,.1f} KL Total")
k2.metric("Avg. Use / Bldg / Day", f"{avg_daily_building:,.0f} L", f"~{avg_weekly_campus:,.0f} L / Campus Wk")
k3.metric("Highest Usage Bldg", f"{top_building['Block']}", f"{top_building['Building_Type']} ({top_share_pct:.1f}%)")
k4.metric(
    "Leak Alerts Detected",
    f"{leak_count} Leaks",
    f"~{est_excess_litres:,.0f} L Excess" if leak_count > 0 else "0 L Excess",
    delta_color="inverse" if leak_count > 0 else "normal"
)
k5.metric("Current Tank Balance", f"{curr_avail_l:,.0f} L", f"of {curr_cap_l:,.0f} L Capacity")

if leak_count > 0:
    latest_leak = leak_events.sort_values("Date", ascending=False).iloc[0]
    st.markdown(f"""
    <div class="alert-banner">
        <strong>🚨 LEAK ALERT DETECTED:</strong> <b>{leak_count} leak anomaly event(s)</b> identified in this window.
        Most recent spike at <b>{latest_leak['Block']} ({latest_leak['Building_Type']})</b> on
        <b>{latest_leak['Date'].strftime('%d %b %Y')}</b> — <b>{latest_leak['Water_Consumption_Litres']:,.1f} L</b> used
        (Remaining Tank Balance: <b>{latest_leak['Available_Tank_Litres']:,.0f} L / {latest_leak['Tank_Capacity_Litres']:,} L</b>).
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <div class="healthy-banner">
        <strong>✅ ALL SYSTEMS HEALTHY:</strong> Zero active leaks detected in the selected window. All 5 campus meters are operational.
    </div>
    """, unsafe_allow_html=True)


tab1, tab2, tab3, tab4 = st.tabs([
    "🛢️ Main Tanks: Capacity & Balance",
    "📊 Daily & Weekly Building Usage",
    "🚨 Leak Detection & Sustainability",
    "🔍 Searchable Data Explorer"
])

with tab1:
    st.subheader(f"Overhead Tank Storage & Autonomy (As of {latest_dt.strftime('%d %b %Y')})")
    st.caption(f"Each building is fitted with a 20,000-Litre main overhead tank. Warning threshold is currently set to {low_tank_threshold}%.")

    avg_burn_by_block = filtered_df.groupby("Block")["Water_Consumption_Litres"].mean().to_dict()
    latest_sorted = latest_tanks.sort_values("Block")

    g_cols = st.columns(len(latest_sorted))
    tank_summary_rows = []

    for idx, (_, row) in enumerate(latest_sorted.iterrows()):
        blk = row["Block"]
        avail = row["Available_Tank_Litres"]
        cap = row["Tank_Capacity_Litres"]
        pct = row["Tank_Level_Percent"]
        avg_burn = avg_burn_by_block.get(blk, 7500)
        days_left = round(avail / avg_burn, 1) if avg_burn > 0 else 0

        is_optimal = pct >= low_tank_threshold
        is_moderate = (pct >= low_tank_threshold - 15) and not is_optimal

        tank_summary_rows.append({
            "Building / Block": f"{blk} ({row['Building_Type']})",
            "Main Tank Capacity": f"{cap:,} L",
            "Available Balance": f"{avail:,.1f} L",
            "Refill Space Needed": f"{row['Empty_Tank_Space_Litres']:,.1f} L",
            "Fill Level": f"{pct:.1f}%",
            "Avg. Daily Use": f"{avg_burn:,.1f} L/day",
            "Est. Tank Autonomy": f"{days_left} Days",
            "Status": "🟢 Optimal" if is_optimal else ("🟡 Refill Soon" if is_moderate else "🔴 Low Reserve")
        })

        with g_cols[idx]:
            bar_color = "#10B981" if is_optimal else ("#F59E0B" if is_moderate else "#EF4444")
            fig_g = go.Figure(go.Indicator(
                mode="gauge+number",
                value=pct,
                number={"suffix": "%", "font": {"size": 24, "family": "JetBrains Mono, monospace"}},
                title={
                    "text": f"<b>{blk}</b><br><span style='font-size:11px;color:#64748B'>{avail:,.0f} / {cap:,} L</span>",
                    "font": {"size": 14, "family": "Plus Jakarta Sans, sans-serif"}
                },
                gauge={
                    "axis": {"range": [0, 100], "tickwidth": 1},
                    "bar": {"color": bar_color, "thickness": 0.72},
                    "threshold": {
                        "line": {"color": "#DC2626", "width": 2.5},
                        "thickness": 0.8,
                        "value": low_tank_threshold
                    },
                    "steps": [
                        {"range": [0, max(10, low_tank_threshold - 15)], "color": "rgba(239, 68, 68, 0.16)"},
                        {"range": [max(10, low_tank_threshold - 15), low_tank_threshold], "color": "rgba(245, 158, 11, 0.16)"},
                        {"range": [low_tank_threshold, 100], "color": "rgba(16, 185, 129, 0.16)"}
                    ]
                }
            ))
            fig_g.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                height=230,
                margin=dict(l=14, r=14, t=48, b=10)
            )
            st.plotly_chart(fig_g, use_container_width=True)

    st.markdown("#### 📋 Building-Wise Tank Capacity & Balance Sheet")
    st.dataframe(pd.DataFrame(tank_summary_rows), use_container_width=True, hide_index=True)


with tab2:
    granularity = st.radio(
        "Time Aggregation View:",
        ["Daily Water Usage (Litres)", "Weekly Water Usage (Litres)"],
        horizontal=True
    )

    col_u1, col_u2 = st.columns([2, 1])

    with col_u1:
        if granularity == "Daily Water Usage (Litres)":
            st.subheader("Daily Water Consumption per Building (Litres)")
            fig_trend = px.line(
                filtered_df,
                x="Date",
                y="Water_Consumption_Litres",
                color="Block",
                hover_data=["Building_Type", "Available_Tank_Litres", "Estimated_Leak_Status"],
                color_discrete_sequence=BRAND_PALETTE
            )
            fig_trend.update_traces(line=dict(width=2.3))
            if leak_count > 0:
                fig_trend.add_trace(go.Scatter(
                    x=leak_events["Date"],
                    y=leak_events["Water_Consumption_Litres"],
                    mode="markers",
                    name="Leak Spike",
                    marker=dict(color="#DC2626", size=11, symbol="diamond", line=dict(width=1.5, color="white"))
                ))
            fig_trend.update_layout(yaxis_title="Litres Used / Day", xaxis_title="", hovermode="x unified")
            st.plotly_chart(style_plotly(fig_trend, 410), use_container_width=True)
        else:
            st.subheader("Weekly Water Consumption per Building (Litres)")
            weekly_df = filtered_df.groupby(["Week_Start", "Block", "Building_Type"])["Water_Consumption_Litres"].sum().reset_index()
            fig_week = px.bar(
                weekly_df,
                x="Week_Start",
                y="Water_Consumption_Litres",
                color="Block",
                barmode="group",
                hover_data=["Building_Type"],
                color_discrete_sequence=BRAND_PALETTE
            )
            fig_week.update_layout(xaxis_title="Week Starting", yaxis_title="Litres Used / Week")
            st.plotly_chart(style_plotly(fig_week, 410), use_container_width=True)

    with col_u2:
        st.subheader("Building Usage Leaderboard")
        rank_df = filtered_df.groupby(["Block", "Building_Type"]).agg(
            Total_Litres=("Water_Consumption_Litres", "sum"),
            Avg_Daily_Litres=("Water_Consumption_Litres", "mean")
        ).reset_index().sort_values("Total_Litres", ascending=True)

        fig_rank = px.bar(
            rank_df,
            x="Total_Litres",
            y="Block",
            orientation="h",
            text=rank_df["Total_Litres"].apply(lambda x: f"{x/1000:,.1f} KL"),
            color="Total_Litres",
            color_continuous_scale=["#62B6CB", "#1B4965", "#091E3A"]
        )
        fig_rank.update_traces(textposition="outside")
        fig_rank.update_layout(coloraxis_showscale=False, xaxis_title="Total Litres Used", yaxis_title="")
        st.plotly_chart(style_plotly(fig_rank, 410), use_container_width=True)

    st.markdown("#### 📊 Building-Wise Consumption & Average Summary")
    b_stats = filtered_df.groupby(["Block", "Building_Type"]).agg(
        Total_Used_Litres=("Water_Consumption_Litres", "sum"),
        Avg_Daily_Litres=("Water_Consumption_Litres", "mean"),
        Peak_Day_Litres=("Water_Consumption_Litres", "max"),
        Min_Day_Litres=("Water_Consumption_Litres", "min"),
        Leak_Count=("Estimated_Leak_Status", lambda s: (s == "Possible Leak").sum())
    ).reset_index().sort_values("Total_Used_Litres", ascending=False)

    b_stats["Est. Avg Weekly (L)"] = (b_stats["Avg_Daily_Litres"] * 7).round(1)
    b_stats["Total_Used_Litres"] = b_stats["Total_Used_Litres"].round(1)
    b_stats["Avg_Daily_Litres"] = b_stats["Avg_Daily_Litres"].round(1)
    st.dataframe(b_stats, use_container_width=True, hide_index=True)


with tab3:
    col_l1, col_l2 = st.columns([1.65, 1])

    with col_l1:
        st.subheader("🚨 Detected Leak Incidents & Statistical Spikes")
        diag_df = filtered_df.copy()
        diag_df["Block_Mean"] = diag_df.groupby("Block")["Water_Consumption_Litres"].transform("mean")
        diag_df["Block_Std"] = diag_df.groupby("Block")["Water_Consumption_Litres"].transform("std").fillna(1)
        diag_df["Z_Score"] = ((diag_df["Water_Consumption_Litres"] - diag_df["Block_Mean"]) / diag_df["Block_Std"]).round(2)

        leaks_only = diag_df[
            (diag_df["Estimated_Leak_Status"] == "Possible Leak") | (diag_df["Z_Score"] >= 2.0)
        ][["Date", "Block", "Building_Type", "Water_Consumption_Litres", "Available_Tank_Litres", "Z_Score", "Estimated_Leak_Status"]].sort_values("Date", ascending=False)

        if not leaks_only.empty:
            leaks_only["Date"] = leaks_only["Date"].dt.strftime("%Y-%m-%d")
            st.dataframe(leaks_only, use_container_width=True, hide_index=True)
        else:
            st.success("No leaks or statistical anomalies detected in the selected filter range.")

    with col_l2:
        st.subheader("🌱 Sustainability & Cost Impact")
        st.caption(f"Calculated dynamically at ₹{tariff_per_kl} per KL (₹{tariff_per_kl/1000:.2f} per Litre).")
        total_cost_inr = total_kl * tariff_per_kl
        leak_loss_inr = (est_excess_litres / 1000.0) * tariff_per_kl
        rwh_potential_l = total_litres * 0.25

        st.metric("Est. Campus Water Cost", f"₹ {total_cost_inr:,.0f}", f"Across {total_kl:,.1f} KL")
        st.metric("Est. Loss from Leaks", f"₹ {leak_loss_inr:,.0f}", f"{est_excess_litres:,.0f} L excess flow", delta_color="inverse")
        st.metric("25% Rainwater Offset Goal", f"{rwh_potential_l:,.0f} L", "Target campus recharge savings")


with tab4:
    st.subheader("🔍 Complete Searchable Telemetry Log")
    st.write(f"Displaying **{len(filtered_df)}** verified sensor logs. Use the sidebar search bar or filters to isolate specific buildings, dates, or leak events.")

    export_df = filtered_df[[
        "Date", "Block", "Building_Type", "Water_Consumption_Litres",
        "Tank_Capacity_Litres", "Available_Tank_Litres", "Tank_Level_Percent",
        "Water_Refilled_Litres", "Estimated_Leak_Status", "Water_Usage_Category", "Day_Type"
    ]].sort_values(["Date", "Block"], ascending=[False, True]).copy()
    export_df["Date"] = export_df["Date"].dt.strftime("%Y-%m-%d")

    st.download_button(
        label="📥 Download Filtered Telemetry Report (CSV)",
        data=export_df.to_csv(index=False).encode("utf-8"),
        file_name="CHRIST_AquaSense_Water_Report.csv",
        mime="text/csv"
    )
    st.dataframe(export_df, use_container_width=True, hide_index=True)