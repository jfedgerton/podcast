import os
import json
import requests
import time
import whisper
import multiprocessing
import random

# Define directories
json_dir = os.path.expanduser("~/data/russia/rss_data")
transcripts_dir = os.path.expanduser("~/data/russia/transcripts")
os.makedirs(transcripts_dir, exist_ok=True)

# Load Whisper model
device = "cuda" if whisper.torch.cuda.is_available() else "cpu"
model = whisper.load_model("small").to(device)

# Define transcription function
def download_and_transcribe(args):
    json_name, idx, audio_url, title = args

    transcript_subdir = os.path.join(transcripts_dir, json_name)
    os.makedirs(transcript_subdir, exist_ok=True)

    try:
        # Random sleep to avoid API overload
        random_sleep = random.randint(1, 5) * 30  # random between 1-5 minutes
        print(f"Sleeping for {random_sleep / 60:.1f} minutes before starting {title}")
        time.sleep(random_sleep)

        response = requests.get(audio_url, stream=True)
        response.raise_for_status()

        audio_filename = f"temp_{json_name}_{idx + 1}.mp3"
        audio_filepath = os.path.join(transcript_subdir, audio_filename)

        with open(audio_filepath, "wb") as audio_file:
            for chunk in response.iter_content(chunk_size=8192):
                audio_file.write(chunk)

        result = model.transcribe(audio_filepath)

        transcript_filename = f"{json_name}_{idx + 1}_{title}.txt"
        transcript_filepath = os.path.join(transcript_subdir, transcript_filename)

        with open(transcript_filepath, "w", encoding="utf-8") as transcript_file:
            transcript_file.write(result["text"])

        os.remove(audio_filepath)
        print(f"Completed transcription: {transcript_filepath}")

    except requests.RequestException as e:
        print(f"Error downloading {audio_url}: {e}")

# Prepare task list
tasks = []

for json_file in os.listdir(json_dir):
    if json_file.endswith(".json"):
        json_name = os.path.splitext(json_file)[0]
        json_path = os.path.join(json_dir, json_file)

        with open(json_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        audio_urls = data.get("episode_audio_url", [])
        episode_titles = data.get("episode_title", [])

        for idx, audio_url in enumerate(audio_urls):
            if audio_url:
                title = episode_titles[idx].replace(" ", "_").replace("/", "_").replace("\\", "_")
                tasks.append((json_name, idx, audio_url, title))

# Save tasks locally
local_tasks_file = os.path.expanduser("~/local_transcription_tasks.json")
with open(local_tasks_file, "w", encoding="utf-8") as task_file:
    json.dump(tasks, task_file, ensure_ascii=False, indent=4)

num_cores = max(multiprocessing.cpu_count() - 3, 1)
pool = multiprocessing.Pool(processes=num_cores)
pool.map(download_and_transcribe, tasks)
pool.close()
pool.join()

print("All transcriptions completed successfully.")

