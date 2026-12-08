"""
Step 2: Clean the raw match JSON and build the SQL database.

Turns every saved match into three tables:
    matches  - one row per game
    players  - one row per player per game (their final board)
    units    - one row per unit on a final board

Writes them to data/clean/*.csv and to the SQLite database data/tft.db.

Run from the project folder:
    python scripts/02_build_database.py
"""

import json
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
MATCH_DIR = PROJECT_DIR / "data" / "raw" / "matches"
CLEAN_DIR = PROJECT_DIR / "data" / "clean"
DB_PATH = PROJECT_DIR / "data" / "tft.db"
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

RANKED_QUEUE_ID = 1100
SETS_TO_KEEP = {14, 15, 16, 17, 18}

# Riot stores a unit's cost as "rarity". These are the normal shop units.
# Anything else (summons, special units) gets cost = None and is left out of the analysis.
RARITY_TO_COST = {0: 1, 1: 2, 2: 3, 4: 4, 6: 5}


def clean_unit_name(character_id):
    """'TFT15_KaiSa' -> 'KaiSa', 'DA_18_Yorick' -> 'Yorick', 'DA_Karma18' -> 'Karma'"""
    name = re.sub(r"^(tft\d+_|da_\d+_|da_)", "", character_id, flags=re.IGNORECASE)
    return re.sub(r"18(?=_|$)", "", name)


match_rows, player_rows, unit_rows = [], [], []
skipped = {"not ranked": 0, "other set": 0, "bad data": 0}

files = sorted(MATCH_DIR.glob("*.json"))
print(f"Reading {len(files)} match files...")

for file in files:
    try:
        match = json.loads(file.read_text())
        info = match["info"]
        match_id = match["metadata"]["match_id"]
        participants = info["participants"]
    except (json.JSONDecodeError, KeyError):
        skipped["bad data"] += 1
        continue

    if info.get("queue_id") != RANKED_QUEUE_ID:
        skipped["not ranked"] += 1
        continue
    if info.get("tft_set_number") not in SETS_TO_KEEP:
        skipped["other set"] += 1
        continue
    # A normal ranked game has 8 players placed 1 through 8
    if sorted(p.get("placement") or 0 for p in participants) != list(range(1, 9)):
        skipped["bad data"] += 1
        continue

    game_time = datetime.fromtimestamp(info["game_datetime"] / 1000, tz=timezone.utc)
    match_rows.append({
        "match_id": match_id,
        "set_number": info["tft_set_number"],
        "game_date": game_time.strftime("%Y-%m-%d"),
        "game_length_min": round(info.get("game_length", 0) / 60, 1),
        "game_version": info.get("game_version", ""),
    })

    for slot, p in enumerate(participants, start=1):
        # The PUUID identifies a real player, so it is replaced with match + slot
        player_id = f"{match_id}_{slot}"
        player_rows.append({
            "player_id": player_id,
            "match_id": match_id,
            "placement": p["placement"],
            "level": p.get("level"),
            "last_round": p.get("last_round"),
            "gold_left": p.get("gold_left"),
            "damage_to_players": p.get("total_damage_to_players"),
        })
        for u in p.get("units", []):
            rarity = u.get("rarity")
            unit_rows.append({
                "player_id": player_id,
                "match_id": match_id,
                "unit_name": clean_unit_name(u.get("character_id", "")),
                "rarity": rarity,
                "cost": RARITY_TO_COST.get(rarity),
                "star_level": u.get("tier"),
                "item_count": len(u.get("itemNames", [])),
            })

matches = pd.DataFrame(match_rows)
players = pd.DataFrame(player_rows)
units = pd.DataFrame(unit_rows)

# Riot sometimes spells the same unit with different capitals ('KogMaw' and 'kogmaw').
# Use the most common spelling for each unit so it counts as one.
if not units.empty:
    key = units["unit_name"].str.lower()
    most_common = units.groupby(key)["unit_name"].agg(lambda s: s.value_counts().index[0])
    units["unit_name"] = key.map(most_common)

if matches.empty:
    raise SystemExit("No ranked Set 14-18 matches found. Run scripts/01_pull_data.py first.")

# Keep whole-number columns as integers (pandas turns them into 1.0, 2.0 when a value is missing)
for col in ["level", "last_round", "gold_left", "damage_to_players"]:
    players[col] = players[col].astype("Int64")
for col in ["rarity", "cost", "star_level"]:
    units[col] = units[col].astype("Int64")

# Save CSVs
matches.to_csv(CLEAN_DIR / "matches.csv", index=False)
players.to_csv(CLEAN_DIR / "players.csv", index=False)
units.to_csv(CLEAN_DIR / "units.csv", index=False)

# Build the SQLite database
with sqlite3.connect(DB_PATH) as conn:
    matches.to_sql("matches", conn, if_exists="replace", index=False)
    players.to_sql("players", conn, if_exists="replace", index=False)
    units.to_sql("units", conn, if_exists="replace", index=False)
    conn.execute("create index if not exists idx_players_match on players(match_id)")
    conn.execute("create index if not exists idx_units_player on units(player_id)")

# Summary
print(f"Skipped: {skipped}")
print(f"\nSaved {len(matches)} matches, {len(players)} boards, {len(units)} units to {DB_PATH.name}")
print("\nMatches per set:")
print(matches["set_number"].value_counts().sort_index().to_string())

unmapped = units[units["cost"].isna()]
if not unmapped.empty:
    print(f"\n{len(unmapped)} units had an unusual rarity and were left out of cost analysis:")
    print(unmapped.groupby(["rarity", "unit_name"]).size().sort_values(ascending=False).head(15).to_string())

print("\nNext step: python scripts/03_run_queries.py")
