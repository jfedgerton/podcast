import json
import os
import pandas as pd

# Define the directory where your transcripts are stored
transcript_dir = '/home/rapiduser/data/transcripts/'

# Your relevant podcast IDs
relevent_pods = [5622251, 1975905, 5418910, 646158, 5141913, 1095972, 5418673, 1564, 740915, 5413572, 4779804, 1583804, 5622164, 25328, 4831055, 5351538]

# Initialize an empty list to hold data
matched_transcripts = []

# Loop through relevant pod IDs and check if corresponding transcript files exist
for pod_id in relevent_pods:
    # Build file search pattern
    pattern = f"transcript_pod{pod_id}_"

    # Look for files in the transcript directory matching the pod_id
    matching_files = [f for f in os.listdir(transcript_dir) if f.startswith(pattern) and f.endswith('.json')]

    for filename in matching_files:
        full_path = os.path.join(transcript_dir, filename)

        # Load JSON content
        with open(full_path, 'r', encoding='utf-8') as file:
            data = json.load(file)

        # Append the loaded data along with pod_id, filename, and filepath to our results list
        matched_transcripts.append({
            'pod_id': pod_id,
            'filename': filename,
            'filepath': full_path,
            'content': data
        })

# Convert to pandas DataFramels
transcripts_df = pd.DataFrame(matched_transcripts)

# Check the results
print(transcripts_df)

# Export DataFrame to CSV on the virtual machine
output_csv_path = '/home/rapiduser/data/russia/matched_transcripts.csv'
transcripts_df.to_csv(output_csv_path, index=False)