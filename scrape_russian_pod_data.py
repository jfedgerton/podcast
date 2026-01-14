import pandas as pd
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import os
import json
from email.utils import parsedate_to_datetime

def get_megaphone_episodes(podcast_identifier, pid):

    # scrape webpage
    url = "https://feeds.megaphone.fm/" + podcast_identifier # megaphone.fm url takes podcast identifier for megaphone.fm (need to manually supply, not podchaser ID)
    response = requests.get(url)
    soup = BeautifulSoup(response.content, "xml")

    # pull podcast title and description
    channel = soup.find("channel")
    channel_title = channel.find("title").text if channel else None
    channel_description = channel.find("description").text if channel else None

    # itemize episodes
    items = soup.find_all("item")

    titles = []
    descriptions = []
    dates = []
    mp3_urls = []

    # pull episode data
    for item in items:
        titles.append(item.find("title").text if item.find("title") else None)
        descriptions.append(item.find("description").text if item.find("description") else None)
        dates.append(item.find("pubDate").text if item.find("pubDate") else None)
        enclosure = item.find("enclosure")
        mp3_urls.append(enclosure["url"] if enclosure and enclosure.has_attr("url") else None)

    # convert date format
    dt = [datetime.strptime(d, "%a, %d %b %Y %H:%M:%S %z").strftime("%Y-%m-%d %H:%M:%S") for d in dates]

    # pull in podchaser data (IDs and airdates) for episodes if we have it
    if os.path.isfile(f"../../data/episodes/eps_pod_{pid}.json"):
        eps = pd.read_json(f"../../data/episodes/eps_pod_{pid}.json")
        ep_ids = []
        for d in dt:
            if d in eps.airdate.values.tolist():
                eid = eps[eps['airdate'] == d].episode_id.values.tolist()[0]
            else:
                eid = None
        ep_ids.append(eid)
    else:
        ep_ids = None

    vals = {"pod_title": channel_title,
           "pod_description": channel_description,
           "pod_id": pid,
           "ep_id": ep_ids,
           "episode_title": titles,
           "episode_description": descriptions,
           "episode_airdate": dt,
           "episode_audio_url": mp3_urls}
    return vals

benny_johnson_arena      = get_megaphone_episodes("bennyjohnsoninthearena", 5622251)
the_benny_show           = get_megaphone_episodes("BENNYMED7549931483", 1975905)
tim_pool_daily           = get_megaphone_episodes("RSV6492283480", 646158)
culture_war_tim_pool     = get_megaphone_episodes("RSV2154841301", 5141913)
timcast_irl              = get_megaphone_episodes("RSV6119586029", 1095972)
rubin_report             = get_megaphone_episodes("FOXM9972001196", 1564)
louder_with_crowder = get_megaphone_episodes("BVDWV7762869899", 900101)

def get_rss_episodes_and_save(rss_url, pid, slug, out_dir):
    vals = get_rss_episodes(rss_url, pid)
    save_podcast_json(vals, out_dir, slug)
    return vals

get_rss_episodes_and_save(
    "https://feeds.libsyn.com/576250/rss",
    pid=900101,
    slug="louder_with_crowder",
    out_dir="../json_data"
)

#tim_pool_daily           = get_megaphone_episodes("RSV6492283480", 5418910)
#timcast                  = get_megaphone_episodes("RSV6119586029", 5418673)
#pseudo_intel_chen        = get_megaphone_episodes("PRAGERU3989592970", 740915)
#lauren_chen              = get_megaphone_episodes("MISSING", 1564)
#bible_study_christiansen = get_megaphone_episodes("MISSING", 1564)
#matt_christiansen        = get_megaphone_episodes("MISSING", 1583804)
#matt_christiansen_hour   = get_megaphone_episodes("MISSING", 5622164)
#beauty_and_the_beta      = get_megaphone_episodes("MISSING", 25328)
#matt_christiansen_media  = get_megaphone_episodes("MISSING", 4831055)
#matt_christiansen_pod    = get_megaphone_episodes("MISSING", 5351538)

# Replace 'podcast_data' with your scraped object (e.g., timcast_irl)
def check_podcast_data(podcast_data):
    num_episodes = len(podcast_data["episode_audio_url"])
    episode_dates = pd.to_datetime(podcast_data["episode_airdate"])

    earliest_date = episode_dates.min()
    latest_date = episode_dates.max()

    print(f"Number of Episodes: {num_episodes}")
    print(f"Earliest Episode Date: {earliest_date}")
    print(f"Latest Episode Date: {latest_date}")

# Example usage:
check_podcast_data(benny_johnson_arena)
check_podcast_data(the_benny_show)
check_podcast_data(tim_pool_daily)
check_podcast_data(culture_war_tim_pool)
check_podcast_data(timcast_irl)
check_podcast_data(rubin_report)

def export_podcast_json(podcast_data, filename):
    filename = os.path.expanduser(filename)  # expand the "~" to your full path
    os.makedirs(os.path.dirname(filename), exist_ok=True)  # automatically create directory if needed
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(podcast_data, f, ensure_ascii=False, indent=4)
    print(f"Data saved to {filename}")

export_podcast_json(benny_johnson_arena, "~/data/russia/rss_data/benny_johnson_arena.json")
export_podcast_json(the_benny_show, "~/data/russia/rss_data/the_benny_show.json")
export_podcast_json(tim_pool_daily, "~/data/russia/rss_data/tim_pool_daily.json")
export_podcast_json(culture_war_tim_pool, "~/data/russia/rss_data/culture_war_tim_pool.json")
export_podcast_json(timcast_irl, "~/data/russia/rss_data/timcast_irl.json")
export_podcast_json(rubin_report, "~/data/russia/rss_data/rubin_report.json")