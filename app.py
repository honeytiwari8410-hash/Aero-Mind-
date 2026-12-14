from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


DATA_FILE = Path(__file__).parent / "sample_drone_data.csv"


def get_health_score(battery: float, temperature: float) -> int:
    """Return a simple score based on battery and temperature."""
    temperature_score = max(0, 100 - max(0, temperature - 25) * 2)
    score = 0.6 * battery + 0.4 * temperature_score
    return round(score)


def get_health_status(battery: float, temperature: float) -> str:
    """Classify a drone using straightforward battery and temperature limits."""
    if battery < 20 or temperature >= 80:
        return "Critical"
    if battery < 40 or temperature >= 65:
        return "Warning"
    return "Normal"


def get_alerts(battery: float, temperature: float) -> str:
    """Create readable alerts for the two monitored conditions."""
    alerts = []
    if battery < 30:
        alerts.append("Low battery")
    if temperature >= 70:
        alerts.append("High temperature")
    return ", ".join(alerts) if alerts else "No active alerts"


st.set_page_config(
    page_title="AeroMind | Drone Health",
    page_icon="🚁",
    layout="wide",
)

st.markdown(
    """
    <style>
    :root {
        --ink: #edf4ff;
        --muted: #91a5c1;
        --line: rgba(144, 178, 221, 0.16);
        --cyan: #62d7ff;
    }
    .stApp {
        background:
            radial-gradient(ellipse at 12% 0%, rgba(32, 112, 172, 0.20), transparent 34%),
            radial-gradient(ellipse at 92% 18%, rgba(65, 75, 174, 0.16), transparent 30%),
            linear-gradient(145deg, #07111f 0%, #091629 52%, #0b1428 100%);
        color: var(--ink);
    }
    [data-testid="stHeader"] { background: rgba(0, 0, 0, 0); }
    [data-testid="stMain"] > div { padding-top: 2rem; }
    h2, h3 { letter-spacing: -0.02em; }
    h2 { margin-top: 1.8rem; }
    .hero {
        position: relative;
        overflow: hidden;
        padding: 28px 32px;
        margin: 0 0 22px 0;
        border: 1px solid rgba(117, 184, 238, 0.25);
        border-radius: 22px;
        background:
            radial-gradient(ellipse at 85% 15%, rgba(47, 166, 230, 0.2), transparent 38%),
            linear-gradient(125deg, rgba(20, 45, 73, 0.98), rgba(13, 27, 49, 0.98));
        box-shadow: 0 22px 55px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255,255,255,0.07);
    }
    .hero:after {
        content: "";
        position: absolute;
        width: 230px;
        height: 230px;
        right: 7%;
        top: -150px;
        border-radius: 50%;
        border: 1px solid rgba(105, 212, 255, 0.2);
        box-shadow: 0 0 0 24px rgba(105, 212, 255, 0.035), 0 0 0 50px rgba(105, 212, 255, 0.025);
        pointer-events: none;
    }
    .hero-eyebrow {
        color: var(--cyan);
        text-transform: uppercase;
        letter-spacing: 0.16em;
        font-size: 0.72rem;
        font-weight: 700;
        margin-bottom: 8px;
    }
    .hero-title {
        color: #f5f8ff;
        font-size: clamp(2rem, 4vw, 2.8rem);
        line-height: 1.05;
        font-weight: 750;
        letter-spacing: -0.055em;
        margin: 0;
    }
    .hero-subtitle { color: #a9bdd6; margin: 9px 0 0 0; font-size: 0.98rem; }
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, rgba(20, 39, 65, 0.96), rgba(13, 27, 47, 0.96));
        border: 1px solid var(--line);
        padding: 17px 20px;
        border-radius: 16px;
        box-shadow: 0 12px 26px rgba(0, 0, 0, 0.16), inset 0 1px 0 rgba(255,255,255,0.045);
        transition: transform 180ms ease, box-shadow 180ms ease;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        box-shadow: 0 18px 34px rgba(0, 0, 0, 0.25), inset 0 1px 0 rgba(255,255,255,0.07);
    }
    [data-testid="stMetricLabel"] { color: var(--muted); }
    [data-testid="stMetricValue"] { color: #f4f7fc; }
    .drone-card {
        --accent: #42d6a4;
        position: relative;
        overflow: hidden;
        min-height: 260px;
        padding: 20px;
        margin: 5px 0 14px 0;
        border: 1px solid rgba(132, 167, 207, 0.2);
        border-radius: 18px;
        background:
            radial-gradient(ellipse at 100% 0%, color-mix(in srgb, var(--accent) 15%, transparent), transparent 42%),
            linear-gradient(150deg, rgba(20, 39, 65, 0.98), rgba(12, 25, 44, 0.98));
        box-shadow: 0 17px 32px rgba(0, 0, 0, 0.23), inset 0 1px 0 rgba(255,255,255,0.07);
        transition: transform 200ms ease, box-shadow 200ms ease, border-color 200ms ease;
        transform: perspective(1000px) rotateX(1deg);
    }
    .drone-card:hover {
        transform: perspective(1000px) translateY(-6px) rotateX(0deg);
        border-color: color-mix(in srgb, var(--accent) 48%, transparent);
        box-shadow: 0 24px 42px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255,255,255,0.1);
    }
    .drone-card:after {
        content: "";
        position: absolute;
        width: 130px;
        height: 130px;
        right: -65px;
        bottom: -76px;
        border: 1px solid color-mix(in srgb, var(--accent) 22%, transparent);
        border-radius: 50%;
        box-shadow: 0 0 0 15px rgba(255,255,255,0.015), 0 0 0 32px rgba(255,255,255,0.012);
        pointer-events: none;
    }
    .drone-head { display: flex; align-items: center; gap: 12px; }
    .drone-icon {
        display: grid;
        place-items: center;
        width: 58px;
        height: 46px;
        color: #c9efff;
        border: 1px solid rgba(106, 211, 255, 0.25);
        border-radius: 13px;
        background: linear-gradient(145deg, rgba(47, 140, 191, 0.28), rgba(33, 75, 120, 0.28));
        box-shadow: inset 0 1px 0 rgba(255,255,255,0.12), 0 6px 15px rgba(0,0,0,0.16);
    }
    .drone-icon svg { width: 52px; height: 36px; filter: drop-shadow(0 3px 4px rgba(61, 190, 255, 0.28)); }
    .drone-name { color: #f4f8ff; font-size: 1.08rem; font-weight: 700; }
    .drone-subtitle { color: var(--muted); font-size: 0.75rem; margin-top: 2px; }
    .status-pill {
        display: inline-block;
        color: var(--accent);
        background: color-mix(in srgb, var(--accent) 11%, transparent);
        border: 1px solid color-mix(in srgb, var(--accent) 34%, transparent);
        border-radius: 999px;
        padding: 5px 9px;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.03em;
        margin: 17px 0 10px 0;
    }
    .health-row { display: flex; justify-content: space-between; color: #bac9dc; font-size: 0.78rem; }
    .health-row strong { color: #f2f7ff; }
    .health-track {
        height: 6px;
        overflow: hidden;
        background: rgba(255,255,255,0.09);
        border-radius: 99px;
        margin: 8px 0 16px 0;
        box-shadow: inset 0 1px 2px rgba(0,0,0,0.3);
    }
    .health-fill {
        height: 100%;
        border-radius: inherit;
        background: linear-gradient(90deg, var(--accent), color-mix(in srgb, var(--accent) 52%, white));
        box-shadow: 0 0 12px color-mix(in srgb, var(--accent) 58%, transparent);
    }
    .sensor-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    .sensor-item {
        padding: 9px 10px;
        border: 1px solid rgba(145, 171, 207, 0.11);
        border-radius: 11px;
        background: rgba(5, 15, 29, 0.26);
    }
    .sensor-label { color: var(--muted); font-size: 0.68rem; }
    .sensor-value { color: #edf4ff; font-size: 0.9rem; font-weight: 650; margin-top: 3px; }
    [data-testid="stAlert"] { border-radius: 14px; border: 1px solid var(--line); }
    [data-testid="stDownloadButton"] button {
        border-radius: 11px;
        border: 1px solid rgba(103, 207, 255, 0.35);
        background: linear-gradient(145deg, #1688b6, #1765a3);
        box-shadow: 0 10px 24px rgba(14, 111, 174, 0.22), inset 0 1px 0 rgba(255,255,255,0.18);
        font-weight: 650;
    }
    @media (max-width: 700px) {
        [data-testid="stMain"] > div { padding-top: 1rem; }
        .hero { padding: 23px 20px; }
        .drone-card { min-height: auto; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <div class="hero-eyebrow">AEROMIND · FLEET OPERATIONS</div>
        <div class="hero-title">Drone health overview</div>
        <p class="hero-subtitle">A clear view of simulated flight telemetry and fleet condition.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if not DATA_FILE.exists():
    st.error(f"Could not find the sample data file: {DATA_FILE.name}")
    st.stop()

drone_data = pd.read_csv(DATA_FILE)
required_columns = {
    "drone_id",
    "battery_percent",
    "temperature_c",
    "speed_mps",
    "altitude_m",
}
missing_columns = required_columns.difference(drone_data.columns)
if missing_columns:
    st.error(f"The sample data is missing columns: {', '.join(sorted(missing_columns))}")
    st.stop()

# Calculate status, score, and alerts from the simulated sensor readings.
drone_data["health_score"] = drone_data.apply(
    lambda row: get_health_score(row["battery_percent"], row["temperature_c"]),
    axis=1,
)
drone_data["status"] = drone_data.apply(
    lambda row: get_health_status(row["battery_percent"], row["temperature_c"]),
    axis=1,
)
drone_data["alerts"] = drone_data.apply(
    lambda row: get_alerts(row["battery_percent"], row["temperature_c"]),
    axis=1,
)

st.subheader("Simulated telemetry")
st.caption("Battery aur temperature adjust karke live status aur alert rules test karein.")
simulation_columns = st.columns(len(drone_data))
for index, (_, drone) in enumerate(drone_data.iterrows()):
    with simulation_columns[index]:
        st.markdown(f"**{drone['drone_id']}**")
        battery = st.slider(
            "Battery (%)",
            min_value=0,
            max_value=100,
            value=int(drone["battery_percent"]),
            key=f"battery_{drone['drone_id']}",
        )
        temperature = st.slider(
            "Temperature (°C)",
            min_value=0,
            max_value=120,
            value=int(drone["temperature_c"]),
            key=f"temperature_{drone['drone_id']}",
        )
        drone_data.loc[index, "battery_percent"] = battery
        drone_data.loc[index, "temperature_c"] = temperature

# Recalculate all derived values from the current slider readings.
drone_data["health_score"] = drone_data.apply(
    lambda row: get_health_score(row["battery_percent"], row["temperature_c"]),
    axis=1,
)
drone_data["status"] = drone_data.apply(
    lambda row: get_health_status(row["battery_percent"], row["temperature_c"]),
    axis=1,
)
drone_data["alerts"] = drone_data.apply(
    lambda row: get_alerts(row["battery_percent"], row["temperature_c"]),
    axis=1,
)

warning_count = (drone_data["status"] == "Warning").sum()
critical_count = (drone_data["status"] == "Critical").sum()

summary_columns = st.columns(3)
summary_columns[0].metric("Fleet health", f"{drone_data['health_score'].mean():.0f} / 100")
summary_columns[1].metric("Drones monitored", len(drone_data))
summary_columns[2].metric(
    "Needs attention",
    int(warning_count + critical_count),
    delta=f"{critical_count} critical · {warning_count} warning",
    delta_color="inverse",
)

st.subheader("Drone fleet")
cards = st.columns(len(drone_data))
for card, (_, drone) in zip(cards, drone_data.iterrows()):
    status_colors = {"Normal": "#42d6a4", "Warning": "#ffbf5b", "Critical": "#ff6b78"}
    accent = status_colors[drone["status"]]
    card.markdown(
        f"""
        <div class="drone-card" style="--accent: {accent};">
            <div class="drone-head">
                <div class="drone-icon">
                    <svg viewBox="0 0 100 60" fill="none" aria-label="Quadcopter illustration">
                        <g stroke="currentColor" stroke-width="4" stroke-linecap="round">
                            <path d="M43 25 25 14M57 25 75 14M43 35 25 46M57 35 75 46"/>
                            <ellipse cx="20" cy="11" rx="11" ry="5"/>
                            <ellipse cx="80" cy="11" rx="11" ry="5"/>
                            <ellipse cx="20" cy="49" rx="11" ry="5"/>
                            <ellipse cx="80" cy="49" rx="11" ry="5"/>
                        </g>
                        <path d="M39 24q11-8 22 0l5 8-5 8q-11 8-22 0l-5-8z" fill="#28749d" stroke="currentColor" stroke-width="2.5"/>
                        <circle cx="50" cy="32" r="4" fill="var(--accent)"/>
                        <path d="M47 24 50 18l3 6" fill="currentColor"/>
                    </svg>
                </div>
                <div>
                    <div class="drone-name">{drone['drone_id']}</div>
                    <div class="drone-subtitle">AUTONOMOUS UNIT</div>
                </div>
            </div>
            <div class="status-pill">● &nbsp;{drone['status'].upper()}</div>
            <div class="health-row"><span>Health score</span><strong>{drone['health_score']} / 100</strong></div>
            <div class="health-track"><div class="health-fill" style="width: {drone['health_score']}%;"></div></div>
            <div class="sensor-grid">
                <div class="sensor-item"><div class="sensor-label">BATTERY</div><div class="sensor-value">{drone['battery_percent']}%</div></div>
                <div class="sensor-item"><div class="sensor-label">TEMPERATURE</div><div class="sensor-value">{drone['temperature_c']} °C</div></div>
                <div class="sensor-item"><div class="sensor-label">SPEED</div><div class="sensor-value">{drone['speed_mps']} m/s</div></div>
                <div class="sensor-item"><div class="sensor-label">ALTITUDE</div><div class="sensor-value">{drone['altitude_m']} m</div></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.subheader("Alerts")
active_alerts = drone_data[drone_data["alerts"] != "No active alerts"]
if active_alerts.empty:
    st.success("All drones are operating within the alert limits.")
else:
    for _, drone in active_alerts.iterrows():
        st.warning(f"{drone['drone_id']}: {drone['alerts']}")

st.subheader("Sensor readings")
battery_chart, temperature_chart = st.columns(2)
with battery_chart:
    battery_figure = px.bar(
        drone_data,
        x="drone_id",
        y="battery_percent",
        color="status",
        color_discrete_map={"Normal": "#42d6a4", "Warning": "#ffbf5b", "Critical": "#ff6b78"},
        title="Battery level",
        labels={"drone_id": "Drone", "battery_percent": "Battery (%)", "status": "Status"},
        range_y=[0, 100],
        template="plotly_dark",
    )
    battery_figure.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        title_font_size=17,
        title_font_color="#eaf3ff",
        font_color="#a9bdd6",
        margin=dict(l=12, r=12, t=55, b=12),
        legend_title_text="",
    )
    battery_figure.update_xaxes(showgrid=False, linecolor="rgba(144,178,221,0.14)")
    battery_figure.update_yaxes(gridcolor="rgba(144,178,221,0.12)", zeroline=False)
    st.plotly_chart(battery_figure, width="stretch")

with temperature_chart:
    temperature_figure = px.bar(
        drone_data,
        x="drone_id",
        y="temperature_c",
        color="status",
        color_discrete_map={"Normal": "#42d6a4", "Warning": "#ffbf5b", "Critical": "#ff6b78"},
        title="Temperature",
        labels={"drone_id": "Drone", "temperature_c": "Temperature (°C)", "status": "Status"},
        template="plotly_dark",
    )
    temperature_figure.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        title_font_size=17,
        title_font_color="#eaf3ff",
        font_color="#a9bdd6",
        margin=dict(l=12, r=12, t=55, b=12),
        legend_title_text="",
    )
    temperature_figure.update_xaxes(showgrid=False, linecolor="rgba(144,178,221,0.14)")
    temperature_figure.update_yaxes(gridcolor="rgba(144,178,221,0.12)", zeroline=False)
    st.plotly_chart(temperature_figure, width="stretch")

st.download_button(
    label="Download drone data as CSV",
    data=drone_data.to_csv(index=False).encode("utf-8"),
    file_name="aeromind_drone_health.csv",
    mime="text/csv",
    type="primary",
)
st.caption(
    "Demo rules: Warning below 40% battery or at 65 °C; "
    "Critical below 20% battery or at 80 °C. Alerts trigger below 30% battery "
    "or at 70 °C. The score is a simple weighted estimate, not a safety guarantee."
)
