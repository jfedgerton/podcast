import os
import json
import requests
import time
import whisper
import random
import re

# Define directories explicitly for local machine
json_dir = r"C:\Users\jxe220000\Dropbox\podcast_analysis\json_data"
transcripts_dir = r"C:\Users\jxe220000\Dropbox\podcast_analysis\transcripts"
os.makedirs(transcripts_dir, exist_ok=True)

# Load Whisper model explicitly for GPU once, outside loop
device = "cuda" if whisper.torch.cuda.is_available() else "cpu"
model = whisper.load_model("small").to(device)

# Define transcription function explicitly at module level
def download_and_transcribe(json_name, idx, audio_url, title):
    transcript_subdir = os.path.join(transcripts_dir, json_name)
    os.makedirs(transcript_subdir, exist_ok=True)

    transcript_filename = f"{json_name}_{idx + 1}_{title}.txt"
    transcript_filepath = os.path.join(transcript_subdir, transcript_filename)

    # Skip if transcript already exists
    if os.path.exists(transcript_filepath):
        print(f"Skipping existing transcript: {transcript_filepath}")
        return

    try:
        response = requests.get(audio_url, stream=True)
        response.raise_for_status()

        audio_filename = f"temp_{json_name}_{idx + 1}.mp3"
        audio_filepath = os.path.join(transcript_subdir, audio_filename)

        with open(audio_filepath, "wb") as audio_file:
            for chunk in response.iter_content(chunk_size=8192):
                audio_file.write(chunk)

        result = model.transcribe(audio_filepath)

        with open(transcript_filepath, "w", encoding="utf-8") as transcript_file:
            transcript_file.write(result["text"])

        os.remove(audio_filepath)
        print(f"Completed transcription: {transcript_filepath}")

    except requests.RequestException as e:
        print(f"Error downloading {audio_url}: {e}")


# Prepare task list
tasks = []
target_shows = {"timcast_irl", "tim_pool_daily", "culture_war_tim_pool",
                "rubin_report", "the_benny_show", "benny_johnson_arena"}  # Only process these

for json_file in os.listdir(json_dir):
    if json_file.endswith(".json"):
        json_name = os.path.splitext(json_file)[0]
        if json_name not in target_shows:
            continue  # Skip all others

        json_path = os.path.join(json_dir, json_file)

        with open(json_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        audio_urls = data.get("episode_audio_url", [])
        episode_titles = data.get("episode_title", [])

        for idx, audio_url in enumerate(audio_urls):
            if audio_url:
                raw_title = episode_titles[idx]
                # Sanitize title for Windows file system
                title = re.sub(r'[<>:"/\\|?*]', '_', raw_title.replace(" ", "_"))

                # Build the corresponding audio filename
                audio_filename = f"temp_{json_name}_{idx + 1}.mp3"

                # Skip if it's the one you want to avoid
                if "temp_timcast_irl_1028" in audio_filename:
                    print(f"Skipping audio file: {audio_filename}")
                    continue

                tasks.append((json_name, idx, audio_url, title))

# Save tasks locally
local_tasks_file = os.path.expanduser(r"C:\Users\jxe220000\Dropbox\podcast_analysis\local_transcription_tasks.json")
with open(local_tasks_file, "w", encoding="utf-8") as task_file:
    json.dump(tasks, task_file, ensure_ascii=False, indent=4)

# Execute transcription tasks sequentially
if __name__ == '__main__':
    for task in tasks:
        download_and_transcribe(*task)

    print("All transcriptions completed successfully.")
