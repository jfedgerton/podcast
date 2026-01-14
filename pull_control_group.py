import json
import requests
from bs4 import BeautifulSoup
from email.utils import parsedate_to_datetime
from pathlib import Path
import pandas as pd
import os


# ============================================================
# CONFIG
# ============================================================

PROJECT_ROOT = Path("..").resolve()
JSON_OUT_DIR = PROJECT_ROOT / "json_data"
JSON_OUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# GENERIC RSS SCRAPER
# ============================================================

def get_rss_episodes(rss_url, pid):
    """
    Generic RSS parser for podcast feeds.
    Works for Libsyn, Megaphone, Simplecast, iHeart, etc.
    """

    response = requests.get(rss_url)
    response.raise_for_status()

    soup = BeautifulSoup(response.content, "xml")

    # ----------------------------
    # Channel-level metadata
    # ----------------------------
    channel = soup.find("channel")
    channel_title = channel.find("title").text if channel and channel.find("title") else None
    channel_description = (
        channel.find("description").text
        if channel and channel.find("description")
        else None
    )

    items = soup.find_all("item")

    titles = []
    descriptions = []
    air_dates = []
    audio_urls = []

    # ----------------------------
    # Episode-level metadata
    # ----------------------------
    for item in items:
        # Title
        titles.append(item.find("title").text if item.find("title") else None)

        # Description
        if item.find("description"):
            descriptions.append(item.find("description").text)
        elif item.find("itunes:summary"):
            descriptions.append(item.find("itunes:summary").text)
        else:
            descriptions.append(None)

        # Air date (robust parsing)
        pubdate = item.find("pubDate")
        if pubdate:
            try:
                air_dates.append(
                    parsedate_to_datetime(pubdate.text)
                    .strftime("%Y-%m-%d %H:%M:%S")
                )
            except Exception:
                air_dates.append(None)
        else:
            air_dates.append(None)

        # Audio URL
        enclosure = item.find("enclosure")
        audio_urls.append(
            enclosure["url"] if enclosure and enclosure.has_attr("url") else None
        )

    # ----------------------------
    # Optional Podchaser join
    # ----------------------------
    ep_ids = None
    eps_path = PROJECT_ROOT / "data" / "episodes" / f"eps_pod_{pid}.json"

    if eps_path.exists():
        eps = pd.read_json(eps_path)
        ep_ids = []
        for d in air_dates:
            if d in eps.airdate.values:
                ep_ids.append(
                    eps.loc[eps.airdate == d, "episode_id"].iloc[0]
                )
            else:
                ep_ids.append(None)

    # ----------------------------
    # Final object (schema preserved)
    # ----------------------------
    vals = {
        "pod_title": channel_title,
        "pod_description": channel_description,
        "pod_id": pid,
        "ep_id": ep_ids,
        "episode_title": titles,
        "episode_description": descriptions,
        "episode_airdate": air_dates,
        "episode_audio_url": audio_urls,
    }

    return vals


# ============================================================
# JSON WRITER
# ============================================================

def save_podcast_json(vals, slug):
    out_path = JSON_OUT_DIR / f"{slug}.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(vals, f, ensure_ascii=False, indent=2)
    print(f"Saved → {out_path}")
    return out_path


# ============================================================
# EXAMPLE USAGE
# ============================================================

if __name__ == "__main__":

    # ----------------------------
    # CONTROL SHOW (Libsyn)
    # ----------------------------
    louder_with_crowder = get_rss_episodes(
        rss_url="https://feeds.libsyn.com/576250/rss",
        pid=900101
    )

    save_podcast_json(
        louder_with_crowder,
        slug="louder_with_crowder"
    )

    howie_carr_radio = get_rss_episodes(
        rss_url="PUT_HOWIE_CARR_RSS_URL_HERE",
        pid=900102
    )

    save_podcast_json(
        howie_carr_radio,
        slug="howie_carr_radio"
    )
