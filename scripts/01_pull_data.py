"""
Step 1: Pull ranked TFT matches from the Riot Games API.

What it does
  1. Gets the current Challenger, Grandmaster and Master players on NA.
  2. For each set (newest first, 18 down to 14), asks Riot for each player's match IDs from that set's dates.
  3. Downloads each match and saves it as a JSON file in data/raw/matches/.
  4. Stops a set once it has MATCHES_PER_SET ranked matches for it, or once
     GIVE_UP_AFTER players in a row add nothing (Riot no longer keeps that set).

You can stop it (Ctrl+C) and run it again at any time. It skips matches it
already downloaded and players it already checked.

Run from the project folder:
    python scripts/01_pull_data.py
"""

import json
import os
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

# ----------------------------------------------------------------------------
# Settings you can change
# ----------------------------------------------------------------------------
PLATFORM = "na1"        # where the player ladder lives (na1, euw1, kr ...)
REGION = "americas"     # where match history lives (americas, europe, asia, sea)
MATCHES_PER_SET = 600   # ranked matches to collect per set (each match = 8 boards)
IDS_PER_PLAYER = 15     # match IDs to take from each player (spreads the sample out)
SECONDS_BETWEEN_CALLS = 1.25  # keeps us under the dev key limit of 100 calls / 2 min
GIVE_UP_AFTER = 40      # skip a set after this many players in a row add no games from it

RANKED_QUEUE_ID = 1100

# Set start/end dates (UTC). Matches are also checked by their set number later,
# so being off by a day here does not matter.
SETS = {
    14: ("2025-04-02", "2025-07-30"),  # Cyber City
    15: ("2025-07-30", "2025-12-03"),  # K.O. Coliseum
    16: ("2025-12-03", "2026-04-15"),  # Lore & Legends
    17: ("2026-04-15", "2026-08-26"),  # Space Gods
    18: ("2026-08-26", "2026-12-01"),  # Enchanted Wilds
}

# ----------------------------------------------------------------------------
# Folders
# ----------------------------------------------------------------------------
PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
MATCH_DIR = RAW_DIR / "matches"
MATCH_DIR.mkdir(parents=True, exist_ok=True)


def load_api_key():
    """Read RIOT_API_KEY from the environment or from the .env file."""
    key = os.environ.get("RIOT_API_KEY", "").strip()
    env_file = PROJECT_DIR / ".env"
    if not key and env_file.exists():
        for line in env_file.read_text().splitlines():
            if line.strip().startswith("RIOT_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not key or key.startswith("RGAPI-xxxx"):
        sys.exit("No API key found. Put RIOT_API_KEY=RGAPI-... in a file named .env "
                 "in the project folder (see .env.example).")
    return key


session = requests.Session()


def riot_get(url, params=None):
    """GET a Riot API url. Waits and retries when Riot says slow down."""
    for attempt in range(6):
        time.sleep(SECONDS_BETWEEN_CALLS)
        try:
            response = session.get(url, params=params, timeout=20)
        except requests.RequestException as error:
            print(f"  network error ({error}), retrying in 5s...")
            time.sleep(5)
            continue

        if response.status_code == 200:
            return response.json()
        if response.status_code == 429:  # rate limited
            wait = int(response.headers.get("Retry-After", 10))
            print(f"  rate limited, waiting {wait}s...")
            time.sleep(wait)
            continue
        if response.status_code in (500, 502, 503, 504):  # Riot server hiccup
            time.sleep(5)
            continue
        if response.status_code in (401, 403):
            sys.exit(f"Riot rejected the API key (status {response.status_code}). "
                     "Dev keys expire every 24 hours: get a new one at "
                     "https://developer.riotgames.com and paste it into .env")
        if response.status_code == 404:
            return None
        if response.status_code == 400 and "decrypt" in response.text.lower():
            sys.exit("Riot couldn't read a saved player ID with this key. Delete "
                     "data/raw/players.json and run the script again.")
        print(f"  unexpected status {response.status_code}: {response.text[:200]}")
        return None
    print("  gave up after 6 attempts")
    return None


def to_epoch(date_text):
    dt = datetime.strptime(date_text, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    return int(dt.timestamp())


def get_top_players():
    """Return a list of PUUIDs for Challenger, Grandmaster and Master players.

    Saved to data/raw/players.json the first time, because the ladder resets
    when a new set launches and would be almost empty for a few weeks.
    """
    players_file = RAW_DIR / "players.json"
    if players_file.exists():
        puuids = json.loads(players_file.read_text())
        print(f"Using saved player list ({len(puuids)} players)")
        return puuids

    puuids = []
    for tier in ["challenger", "grandmaster", "master"]:
        url = f"https://{PLATFORM}.api.riotgames.com/tft/league/v1/{tier}"
        data = riot_get(url, params={"queue": "RANKED_TFT"})
        entries = (data or {}).get("entries", [])
        for entry in entries:
            if entry.get("puuid"):
                puuids.append(entry["puuid"])
        print(f"{tier}: {len(entries)} players")
    puuids = list(dict.fromkeys(puuids))  # drop duplicates
    random.Random(42).shuffle(puuids)     # mix tiers so each set gets a blend
    if puuids:
        players_file.write_text(json.dumps(puuids))
    return puuids


def match_path(match_id):
    return MATCH_DIR / f"{match_id}.json"


def count_ranked_matches_on_disk():
    """Count saved ranked matches per set (used when resuming)."""
    counts = {set_number: 0 for set_number in SETS}
    for file in MATCH_DIR.glob("*.json"):
        try:
            info = json.loads(file.read_text())["info"]
        except (json.JSONDecodeError, KeyError):
            continue
        if info.get("queue_id") == RANKED_QUEUE_ID and info.get("tft_set_number") in counts:
            counts[info["tft_set_number"]] += 1
    return counts


def load_progress(set_number):
    file = RAW_DIR / f"progress_set{set_number}.json"
    if file.exists():
        return json.loads(file.read_text())
    return {"players_done": [], "match_ids": []}


def save_progress(set_number, progress):
    file = RAW_DIR / f"progress_set{set_number}.json"
    file.write_text(json.dumps(progress))


def main():
    session.headers.update({"X-Riot-Token": load_api_key()})

    print("Getting the top player ladder...")
    players = get_top_players()
    if not players:
        sys.exit("No players returned. Check your key and PLATFORM setting.")

    ranked_counts = count_ranked_matches_on_disk()

    # Newest set first, so the sets Riot still has data for get pulled before older ones
    for set_number in sorted(SETS, reverse=True):
        start_date, end_date = SETS[set_number]
        progress = load_progress(set_number)
        done = set(progress["players_done"])
        known_ids = set(progress["match_ids"])

        # Split the set into 4 time chunks so the sample covers early and late patches
        start, end = to_epoch(start_date), min(to_epoch(end_date), int(time.time()))
        chunk = (end - start) // 4

        print(f"\n=== Set {set_number}: {ranked_counts[set_number]} ranked matches saved so far ===")
        empty_in_a_row = 0
        for i, puuid in enumerate(players):
            if ranked_counts[set_number] >= MATCHES_PER_SET:
                break
            if empty_in_a_row >= GIVE_UP_AFTER:
                print(f"  {GIVE_UP_AFTER} players in a row added no Set {set_number} games. "
                      "Riot likely no longer keeps this set's matches. Moving on.")
                break
            if puuid in done:
                continue

            chunk_start = start + (i % 4) * chunk
            url = f"https://{REGION}.api.riotgames.com/tft/match/v1/matches/by-puuid/{puuid}/ids"
            ids = riot_get(url, params={"startTime": chunk_start,
                                        "endTime": chunk_start + chunk,
                                        "count": IDS_PER_PLAYER}) or []

            new_ids = [m for m in ids if m not in known_ids]
            added = other = missing = 0
            for match_id in new_ids:
                known_ids.add(match_id)
                if match_path(match_id).exists():
                    continue
                match = riot_get(f"https://{REGION}.api.riotgames.com/tft/match/v1/matches/{match_id}")
                if not match:
                    missing += 1  # Riot listed the game but no longer has its details
                    continue
                match_path(match_id).write_text(json.dumps(match))
                info = match.get("info", {})
                if info.get("queue_id") == RANKED_QUEUE_ID and info.get("tft_set_number") in ranked_counts:
                    ranked_counts[info["tft_set_number"]] += 1
                    if info["tft_set_number"] == set_number:
                        added += 1
                else:
                    other += 1  # Double Up, normals, Revival, etc.

            empty_in_a_row = 0 if added else empty_in_a_row + 1
            done.add(puuid)
            progress["players_done"] = list(done)
            progress["match_ids"] = list(known_ids)
            save_progress(set_number, progress)
            print(f"  player {len(done)}: +{len(new_ids)} ids ({added} ranked, {other} other modes, "
                  f"{missing} missing) | set {set_number}: {ranked_counts[set_number]}/{MATCHES_PER_SET}")

        if ranked_counts[set_number] < MATCHES_PER_SET:
            print(f"  Set {set_number} finished with {ranked_counts[set_number]} matches. "
                  "That's OK, the analysis works with fewer.")

    print("\nDone. Ranked matches per set:", ranked_counts)
    print("Next step: python scripts/02_build_database.py")


if __name__ == "__main__":
    main()
