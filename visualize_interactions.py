import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os
from datetime import datetime
import matplotlib.dates as mdates

def parse_time(time_str):
    """Parses time string like '12:29:33 pm' into a datetime object (dummy date)."""
    try:
        return datetime.strptime(time_str, '%I:%M:%S %p')
    except ValueError:
        return datetime.strptime(time_str, '%I:%M:%S %p')

def visualize_timeline(csv_file, output_file):
    # Load data
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"Error: File not found at {csv_file}")
        return

    # Convert Global_Timestamp to datetime objects
    # We use a dummy date because we only care about relative time or time of day
    df['Timestamp_Obj'] = df['Global_Timestamp'].apply(parse_time)

    # Create a combined label for Y-axis first to use for grouping
    df['Participant_Label'] = df['Participant_ID'].astype(str) + " (" + df['Condition'] + ")"

    # Calculate relative time in seconds for each participant AND condition (Session)
    df['Relative_Time'] = 0.0
    
    # Group by the unique label (which represents a specific session)
    unique_sessions = df['Participant_Label'].unique()
    
    for session in unique_sessions:
        mask = df['Participant_Label'] == session
        # Find start time for this specific session
        start_time = df.loc[mask, 'Timestamp_Obj'].min()
        
        # Calculate difference in seconds
        df.loc[mask, 'Relative_Time'] = (df.loc[mask, 'Timestamp_Obj'] - start_time).dt.total_seconds() / 60.0 # Minutes

    # Sort by Participant ID and Condition for better plotting order
    df.sort_values(by=['Condition', 'Participant_ID'], inplace=True)

    # Plotting
    plt.figure(figsize=(15, 10))
    sns.set_theme(style="whitegrid")

    # Create a numeric index for participants for plotting
    participants_unique = df['Participant_Label'].unique()
    y_mapping = {label: i for i, label in enumerate(participants_unique)}
    df['Y_Index'] = df['Participant_Label'].map(y_mapping)

    # Define offsets for each input type to avoid overlap
    offset_mapping = {
        "System Response": 0.15,
        "Event Prompt": 0.0,
        "Participant Speech": -0.15
    }
    df['Y_Offset'] = df['Input_Type'].map(offset_mapping).fillna(0)
    df['Y_Final'] = df['Y_Index'] + df['Y_Offset']

    # Define custom colors for better distinction
    custom_palette = {
        "System Response": "#e41a1c", # Red
        "Event Prompt": "#377eb8",    # Blue
        "Participant Speech": "#4daf4a" # Green
    }

    # Create the scatter plot
    ax = sns.scatterplot(
        data=df, 
        x="Relative_Time", 
        y="Y_Final", 
        hue="Input_Type", 
        alpha=0.7, 
        s=30, # size
        palette=custom_palette,
        edgecolor="w", # white edge for better visibility
        linewidth=0.5
    )

    # Set Y-ticks to be the participant labels
    plt.yticks(ticks=range(len(participants_unique)), labels=participants_unique)
    plt.ylim(-0.5, len(participants_unique) - 0.5)

    plt.title("Interaction Timeline per Participant", fontsize=16)
    plt.xlabel("Time since start (minutes)", fontsize=12)
    plt.ylabel("Participant (Condition)", fontsize=12)
    plt.legend(title="Interaction Type", bbox_to_anchor=(1.05, 1), loc='upper left')
    
    plt.tight_layout()
    
    # Save plot
    plt.savefig(output_file, dpi=300)
    print(f"Plot saved to {output_file}")

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    input_csv = os.path.join(script_dir, "analysis", "parsed_transcripts.csv")
    output_png = os.path.join(script_dir, "analysis", "interaction_timeline.png")
    
    # Check if input exists
    if not os.path.exists(input_csv):
        print(f"Input CSV not found at: {input_csv}")
        # Fallback path check
        input_csv = r"./analysis/parsed_transcripts.csv"
        if not os.path.exists(input_csv):
             print("Could not find input CSV.")
             exit(1)

    print(f"Reading from: {input_csv}")
    visualize_timeline(input_csv, output_png)
