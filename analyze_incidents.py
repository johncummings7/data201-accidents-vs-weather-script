import pandas as pd
import matplotlib.pyplot as plt

# ============= Load Data =============
DATA_PATH = "Calgary_Weather_Incidents_2020_2025.csv"  # Update if needed
df = pd.read_csv(DATA_PATH)

# Parse datetime & add month
df['date'] = pd.to_datetime(df['date'])
df['month'] = df['date'].dt.month

# Numeric weather columns
numeric_cols = [
    "temp", "tempmax", "tempmin", "humidity", "precip",
    "snow", "snowdepth", "windspeed", "windgust",
    "visibility", "cloudcover"
]

# Categorical weather columns
categorical_cols = ["conditions", "month"]

# ============= Binning Rules =============
binning_rules = {

    # Avg temp throughout the day
    "temp": [-50, 0, 10, 20, 30, 50],

    # Max temp measured that day
    "tempmax": [-50, 0, 10, 20, 30, 50],

    # Min temp measured that day
    "tempmin": [-50, 0, 10, 20, 30, 50],

    # Avg air humidity
    "humidity": [0, 25, 50, 75, 100],

    # Total precip
    "precip": [-0.1, 0, 2, 5, 100],

    # Snowfall for 1 day
    "snow": [-0.1, 0, 2, 10, 100],

    # Total snow measured on ground
    "snowdepth": [-0.1, 0, 2, 10, 100],

    # Avg windspeed
    "windspeed": [0, 10, 20, 40, 100],

    # Highest recorded wind gust
    "windgust": [0, 20, 40, 60, 120],

    #  Distance you can see
    "visibility": [0, 2, 5, 10, 20, 100],

    # % of sky covered
    "cloudcover": [0, 25, 50, 75, 100]
}

# ============= Helper Functions =============
def plot_scatter(x_col, y_col="incident_count"):
    plt.scatter(df[x_col], df[y_col], alpha=0.5)
    plt.xlabel(x_col.capitalize())
    plt.ylabel("Number of Incidents")
    plt.title(f"Incidents vs {x_col.capitalize()}")
    plt.show()

def plot_bar(group_col, y_col="incident_count", top_n=15):
    means = (
        df.groupby(group_col, observed=False)[y_col]   # <-- FIXED
        .mean()
        .sort_values(ascending=False)
        .head(top_n)
    )
    means.plot(kind="bar", figsize=(10,5))
    plt.ylabel("Average Daily Incidents")
    plt.title(f"Average Incidents by {group_col.capitalize()} (Top {top_n})")
    plt.xticks(rotation=45, ha="right")
    plt.show()
    print(means)

def plot_time_series():
    df.set_index("date")["incident_count"].plot(figsize=(12,4))
    plt.ylabel("Number of Incidents")
    plt.title("Daily Incidents Over Time")
    plt.show()

def average_by_binned_metric(metric, y_col="incident_count"):
    if metric not in binning_rules:
        print(f"No binning rule for {metric}.")
        return
    bins = binning_rules[metric]
    labels = [f"{bins[i]}–{bins[i+1]}" for i in range(len(bins)-1)]
    df[f"{metric}_bin"] = pd.cut(df[metric], bins=bins, labels=labels)
    plot_bar(f"{metric}_bin", y_col)

# ============= Main Menu =============
def main():
    while True:
        print("\nSelect an analysis option:")
        print("1 - Incidents vs Numeric Metric (scatter)")
        print("2 - Average Incidents by Metric (categorical or binned)")
        print("3 - Daily Incident Time Series")
        print("0 - Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            print("\nAvailable numeric metrics:")
            for i, col in enumerate(numeric_cols, 1):
                print(f"{i}. {col}")
            metric = input("Choose metric name: ")
            if metric in numeric_cols:
                plot_scatter(metric)
            else:
                print("Invalid metric.")

        elif choice == "2":
            print("\nAvailable categorical metrics:", categorical_cols)
            print("Available binned numeric metrics:", list(binning_rules.keys()))
            metric = input("Choose metric name: ")
            if metric in categorical_cols:
                plot_bar(metric)
            elif metric in binning_rules:
                average_by_binned_metric(metric)
            else:
                print("Invalid metric.")

        elif choice == "3":
            plot_time_series()

        elif choice == "0":
            print("Exiting program.")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()


