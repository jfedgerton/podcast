import os
import json
import re
from pathlib import Path

json_dir = r"/Users/spencerkuhn/Dropbox/podcast_analysis/json_data"
transcript_dir = r"/Users/spencerkuhn/Dropbox/podcast_analysis/transcripts"
output_filename = os.path.join(json_dir, "episode_names.json")

target_shows = {
    "timcast_irl", "tim_pool_daily", "culture_war_tim_pool",
    "rubin_report", "the_benny_show", "benny_johnson_arena"
}

episode_name_dictionary = {}
for show_name in target_shows:
    transcribed_indices = {}
    transcribed_episode_names = os.listdir(os.path.join(transcript_dir, show_name))
    unmatched_episodes = 0

    for transcript_episode in transcribed_episode_names:
        if transcript_episode.endswith(".txt"):
            transcript_index = Path(transcript_episode).stem
            transcript_index = re.sub(f"^{show_name}_", "", transcript_index, 1).split("_")[0]
            transcript_index = int(transcript_index)
            transcribed_indices[transcript_index] = transcript_episode

    json_path = os.path.join(json_dir, f"{show_name}.json")
    with open(json_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    episode_titles = data.get("episode_title", [])

    for i in range(1, len(episode_titles) + 1):
        if i in transcribed_indices.keys():
            episode_name_dictionary[episode_titles[i - 1]] = transcribed_indices[i]
        else:
            episode_name_dictionary[episode_titles[i - 1]] = "NA"
            unmatched_episodes += 1

    print(f"Found {unmatched_episodes} episodes for '{show_name}'")

with open(output_filename, 'w') as file:
    json.dump(episode_name_dictionary, file, indent=4)