# SD321 Final Project
# NASCAR Performance Analysis
# Team: rustees_medicated_bumper_ointement_racing_team

import pandas as pd
import matplotlib.pyplot as plt
import os

# Create output folders
os.makedirs("Results", exist_ok=True)
os.makedirs("Graphs", exist_ok=True)

print("NASCAR Analysis Started")

# Load datasets
lap_info = pd.read_csv("Data/Lap_Info.csv")
events = pd.read_csv("Data/Events.csv")
race_events = pd.read_csv("Data/Race_Events.csv")
pitstops = pd.read_csv("Data/Pitstop_Info.csv")
drivers = pd.read_csv("Data/Driver_Info.csv")
teams = pd.read_csv("Data/Team_Info.csv")

# Standardize column names
for df in [lap_info, events, race_events, pitstops, drivers, teams]:
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )


# QUESTION 3: Which drivers gain the most positions during green-flag racing? Using knowledge from previous classes in python to help solve, apologies if some of the code is unfamilar. You can ask me to explain anything at anytime.

# Assign priority to flag conditions
flag_priority = {"Green": 1, "Finish": 2, "Yellow": 3, "Red": 4}

event_flags = events.copy()
event_flags["flag"] = event_flags["flag"].astype("string").str.strip()
event_flags = event_flags[event_flags["flag"].isin(flag_priority)].copy()
event_flags["priority"] = event_flags["flag"].map(flag_priority)

# Determine the flag condition for each race and lap
green_flags = event_flags.groupby(["race_id", "lap"])["priority"].max().reset_index()
green_flags["is_green"] = green_flags["priority"] == 1
green_flags = green_flags[green_flags["lap"] > 0].sort_values(["lap", "race_id"])

# Match each lap with the most recent flag condition
green_laps = lap_info.sort_values(["lap", "race_id"]).copy()
green_laps = pd.merge_asof(
    green_laps, green_flags[["race_id", "lap", "is_green"]],
    on="lap", by="race_id", direction="backward"
)
green_laps["is_green"] = green_laps["is_green"].fillna(False)

# Calculate position changes between consecutive laps
green_laps = green_laps.sort_values(["race_id", "driver_id", "lap"])
grouped = green_laps.groupby(["race_id", "driver_id"])
green_laps["previous_position"] = grouped["position"].shift(1)
green_laps["previous_lap"] = grouped["lap"].shift(1)
green_laps["previous_green"] = grouped["is_green"].shift(1)

green_laps["positions_gained"] = (
    green_laps["previous_position"] - green_laps["position"]
)

# Keep consecutive green-flag laps
green_changes = green_laps[
    (green_laps["is_green"]) &
    (green_laps["previous_green"]) &
    (green_laps["lap"] == green_laps["previous_lap"] + 1)
]

# Calculate driver rankings
q3_results = green_changes.groupby("driver_id").agg(
    total_positions_gained=("positions_gained", "sum"),
    average_positions_gained=("positions_gained", "mean"),
    green_lap_intervals=("positions_gained", "count")
).reset_index()

q3_results = q3_results.merge(
    drivers[["driver_id", "driver_name"]].drop_duplicates("driver_id"),
    on="driver_id", how="left"
).sort_values("total_positions_gained", ascending=False)

print("\nQUESTION 3 RESULTS")
print(q3_results.to_string(index=False))

q3_results.to_csv("Results/Q3_Results.csv", index=False)
# QUESTION 3 GRAPH: Top 10 Green-Flag Drivers

top_green_drivers = q3_results.head(10).sort_values(
    "total_positions_gained"
)

plt.figure(figsize=(12, 7))

plt.barh(
    top_green_drivers["driver_name"],
    top_green_drivers["total_positions_gained"]
)

plt.xlabel("Total Positions Gained")
plt.ylabel("Driver")
plt.title("Top 10 Drivers by Positions Gained During Green-Flag Racing")

plt.tight_layout()
plt.savefig("Graphs/Q3_Top_10_Green_Flag_Drivers.png")
plt.close()

# QUESTION 5: Which drivers and teams gain or lose the most positions during pit cycles? Using knowledge from previous classes in python to help solve, apologies if some of the code is unfamilar. You can ask me to explain anything at anytime.

# Remove invalid records and lap-zero placeholders
valid_pitstops = pitstops[
    (pitstops["total_duration"] > 0) &
    (pitstops["driver_id"].notna()) &
    (pitstops["positions_gained_lost"].notna()) &
    (pitstops["lap"] > 0)
].copy()

# Calculate driver results
q5_drivers = valid_pitstops.groupby("driver_id").agg(
    total_positions_gained_lost=("positions_gained_lost", "sum"),
    average_positions_gained_lost=("positions_gained_lost", "mean"),
    total_pitstops=("positions_gained_lost", "count")
).reset_index()

q5_drivers = q5_drivers.merge(
    drivers[["driver_id", "driver_name"]].drop_duplicates("driver_id"),
    on="driver_id", how="left"
).sort_values("total_positions_gained_lost", ascending=False)

print("\nQUESTION 5 DRIVER RESULTS")
print(q5_drivers.to_string(index=False))

q5_drivers.to_csv("Results/Q5_Driver_Results.csv", index=False)

# Only include drivers with one unique team assignment
team_counts = drivers.groupby("driver_id")["team_id"].nunique()
single_team_ids = team_counts[team_counts == 1].index

driver_teams = drivers[
    drivers["driver_id"].isin(single_team_ids)
][["driver_id", "team_id"]].drop_duplicates("driver_id")

# Calculate team results
team_stops = valid_pitstops.merge(driver_teams, on="driver_id", how="inner")

q5_teams = team_stops.groupby("team_id").agg(
    total_positions_gained_lost=("positions_gained_lost", "sum"),
    average_positions_gained_lost=("positions_gained_lost", "mean"),
    total_pitstops=("positions_gained_lost", "count")
).reset_index()

q5_teams = q5_teams.merge(
    teams[["team_id", "team"]].drop_duplicates("team_id"),
    on="team_id", how="left"
).sort_values("total_positions_gained_lost", ascending=False)

print("\nQUESTION 5 TEAM RESULTS")
print(q5_teams.to_string(index=False))

q5_teams.to_csv("Results/Q5_Team_Results.csv", index=False)

# QUESTION 5 GRAPH: Top 10 Pit-Stop Drivers

top_pit_drivers = q5_drivers.head(10).sort_values(
    "total_positions_gained_lost"
)

plt.figure(figsize=(12, 7))

plt.barh(
    top_pit_drivers["driver_name"],
    top_pit_drivers["total_positions_gained_lost"]
)

plt.xlabel("Total Positions Gained or Lost")
plt.ylabel("Driver")
plt.title("Top 10 Drivers by Positions Gained or Lost During Pit Stops")

plt.tight_layout()
plt.savefig("Graphs/Q5_Top_10_Pitstop_Drivers.png")
plt.close()

# QUESTION 5 GRAPH: Top 10 Pit-Stop Teams

top_pit_teams = q5_teams.head(10).sort_values(
    "total_positions_gained_lost"
)

plt.figure(figsize=(12, 7))

plt.barh(
    top_pit_teams["team"],
    top_pit_teams["total_positions_gained_lost"]
)

plt.xlabel("Total Positions Gained or Lost")
plt.ylabel("Team")
plt.title("Top 10 Teams by Positions Gained or Lost During Pit Stops")

plt.tight_layout()
plt.savefig("Graphs/Q5_Top_10_Pitstop_Teams.png")
plt.close()