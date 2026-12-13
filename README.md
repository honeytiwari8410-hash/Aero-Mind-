# AeroMind – Mini Drone Health Monitoring System

AeroMind is a small, beginner-friendly Streamlit dashboard that monitors three
simulated drones. It reads sensor values from a CSV file and uses simple rules
to show each drone's status, health score, and alerts.

## Features

- Battery, temperature, speed, and altitude cards for each drone
- Normal, Warning, and Critical status labels
- A 0–100 health score based on battery and temperature
- Alerts for low battery and high temperature
- Battery and temperature charts
- CSV download with the calculated scores, statuses, and alerts

## Requirements

- Python 3.9 or newer
- pip

## Run the project

Open a terminal in this folder, then install the dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the dashboard:

```bash
streamlit run app.py
```

Streamlit opens the dashboard in your browser. If it does not open automatically,
visit the local URL printed in the terminal (usually `http://localhost:8501`).

## How the rules work

- **Critical:** battery below 20%, or temperature at least 80 °C
- **Warning:** battery below 40%, or temperature at least 65 °C
- **Normal:** all other readings
- **Alerts:** battery below 30%, or temperature at least 70 °C
- **Health score:** 60% battery score plus 40% temperature score. The temperature
  score starts at 100 and decreases by 2 points per degree above 25 °C, with a
  floor of 0.

All readings in `sample_drone_data.csv` are simulated and intended for a demo.
The score and rules are educational examples, not real flight-safety guidance.
