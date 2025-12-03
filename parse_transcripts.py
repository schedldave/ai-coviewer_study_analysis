import os
import csv
import re

def parse_line(line):
    """
    Parses a single line of the transcript.
    Returns a dictionary with parsed components or None if not a relevant line.
    """
    # Regex to capture timestamp and speaker
    # Example: [12:29:33 pm] User: ...
    match = re.match(r'\[(\d{1,2}:\d{2}:\d{2} [apAP][mM])\] (User|System): (.*)', line)
    if not match:
        return None

    global_timestamp = match.group(1)
    speaker = match.group(2)
    content = match.group(3)
    
    input_type = "System Response"
    event_timestamp = ""
    
    if speaker == "User":
        # Check if it's an event prompt (starts with [)
        # Example: [00:31:56.484] Clearance by ...
        event_match = re.match(r'\[(\d{2}:\d{2}:\d{2}\.\d{3})\] (.*)', content)
        if event_match:
            input_type = "Event Prompt"
            event_timestamp = event_match.group(1)
            # We keep the full content as requested, or should we strip the timestamp?
            # The prompt says: "Im System ist zusätzlich auch noch weitere Information versteckt, die ich gerne extrahieren möchte."
            # and "Der Event-prompt ist immer so aufgebaut, dass er mit einem Timestamp ... beginnt"
            # I will keep the full content in the 'Content' column for now, as it contains the event details.
        else:
            input_type = "Participant Speech"
    
    # Calculate word count
    word_count = len(content.split())
    
    return {
        "Global_Timestamp": global_timestamp,
        "Speaker": speaker,
        "Input_Type": input_type,
        "Event_Timestamp": event_timestamp,
        "Content": content,
        "Word_Count": word_count
    }

def process_files(root_dir, output_file):
    """
    Recursively finds all .txt files in root_dir and processes them.
    Writes output to output_file CSV.
    """
    
    headers = ["Participant_ID", "Condition", "Global_Timestamp", "Speaker", "Input_Type", "Event_Timestamp", "Content", "Word_Count", "File_Path"]
    
    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=headers)
        writer.writeheader()
        
        for subdir, dirs, files in os.walk(root_dir):
            for file in files:
                if file.endswith(".txt"):
                    file_path = os.path.join(subdir, file)
                    
                    # Extract Participant ID and Condition from path/filename
                    # Path example: .../participant1/1_extroverted.txt
                    # Participant ID: participant1 (from folder) or 1 (from filename)
                    # Condition: extroverted
                    
                    path_parts = os.path.normpath(file_path).split(os.sep)
                    participant_id_folder = path_parts[-2] # e.g. participant1
                    
                    filename_no_ext = os.path.splitext(file)[0]
                    # Assuming filename format: {id}_{condition}
                    try:
                        file_id, condition = filename_no_ext.split('_', 1)
                    except ValueError:
                        # Fallback if filename doesn't match expected format
                        file_id = filename_no_ext
                        condition = "unknown"

                    # Use folder name as primary ID if needed, or file_id. Let's use file_id for now as it seems cleaner.
                    participant_id = file_id 

                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            for line in f:
                                line = line.strip()
                                if not line:
                                    continue
                                
                                parsed_data = parse_line(line)
                                if parsed_data:
                                    row = {
                                        "Participant_ID": participant_id,
                                        "Condition": condition,
                                        "Global_Timestamp": parsed_data["Global_Timestamp"],
                                        "Speaker": parsed_data["Speaker"],
                                        "Input_Type": parsed_data["Input_Type"],
                                        "Event_Timestamp": parsed_data["Event_Timestamp"],
                                        "Content": parsed_data["Content"],
                                        "Word_Count": parsed_data["Word_Count"],
                                        "File_Path": file_path
                                    }
                                    writer.writerow(row)
                    except Exception as e:
                        print(f"Error reading {file_path}: {e}")

if __name__ == "__main__":
    # Adjust these paths as necessary
    script_dir = os.path.dirname(os.path.abspath(__file__))
    # Updated path based on actual structure
    transcripts_dir = os.path.join(script_dir, "data", "UserStudy", "Transkripte")
    # Output to analysis folder
    output_csv = os.path.join(script_dir, "analysis", "parsed_transcripts.csv")
    
    # Create analysis directory if it doesn't exist
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    
    if not os.path.exists(transcripts_dir):
        print(f"Transcripts directory not found at: {transcripts_dir}")
        # Try finding it recursively if the structure is different
        found = False
        for root, dirs, files in os.walk(script_dir):
            if "Transkripte" in dirs:
                transcripts_dir = os.path.join(root, "Transkripte")
                found = True
                break
        if not found:
             print("Could not locate 'Transkripte' directory.")
             exit(1)

    print(f"Input Directory: {transcripts_dir}")
    print(f"Output File: {output_csv}")
    
    process_files(transcripts_dir, output_csv)
    print("Done.")
