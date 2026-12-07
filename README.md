# Are 5-Costs Overrated? A Teamfight Tactics Data Analysis

**By Patrick Harris** · Python · SQL (SQLite) · Tableau

## Overview & Objective
In Teamfight Tactics (TFT), 5-cost champions are the rarest and most expensive units in the shop. Players often go out of their way to level up and roll for them. This project uses ranked match data from five TFT sets to test whether 5-costs are actually worth that investment, or whether players are overpaying for them.

## Questions
1. **Cost vs. star level:** At the same player level, is a higher-cost unit worth more than a higher star level? For example, is a 1-star 5-cost better than a 2-star 4-cost?
2. **Stacking 5-costs:** Among players at the same level, does each extra 5-cost on the board keep improving placement, or do the gains flatten out?
3. **Overrated units:** Which individual 5-cost champions are played a lot but don't deliver (overrated), and which are underplayed but strong (underrated)?

## Data
- **Source:** the official [Riot Games API](https://developer.riotgames.com/) (`tft-league-v1` and `tft-match-v1`).
- **Sample:** ranked games played by NA Challenger, Grandmaster and Master players across **Sets 14–18** (April 2025 – December 2026). The target is 600 matches per set, and every match gives 8 final boards.
- **Tables built:**

| table | one row per | key columns |
|---|---|---|
| `matches` | game | `match_id`, `set_number`, `game_date` |
| `players` | player per game (final board) | `player_id`, `match_id`, `placement`, `level` |
| `units` | unit on a final board | `player_id`, `unit_name`, `cost`, `star_level`, `item_count` |

**Cleaning steps (Python):**
- Kept only ranked games (queue 1100) from Sets 14–18, and dropped any game without exactly 8 players placed 1–8.
- Converted Riot's internal `rarity` code into gold cost (0→1, 1→2, 2→3, 4→4, 6→5). Summons and special units with other codes were left out.
- Stripped set prefixes from unit names (`TFT15_KaiSa` → `KaiSa`).
- Replaced player IDs (PUUIDs) with an anonymous `match_id + slot` key so no real accounts are published.

## Method
`Riot API → Python (pull + clean) → SQLite (analysis queries) → CSV → Tableau (visuals)`

**Key analytical decision: controlling for player level.** A naive query ("average placement of boards with 5-costs") makes 5-costs look amazing, but that mostly reflects survivorship. You only end a game with 5-costs if you lived long enough and got rich enough to reach level 9–10, and those players were already winning. Every question here compares players **at the same level**, and Question 3 measures each unit against a typical board at the same level (`vs_same_level`). To see how much this matters, compare the raw `avg_placement` column with `vs_same_level` in Question 3's output.

## Analysis & Findings
> Fill these in after running the pipeline. Each question has a Tableau chart and a CSV in `output/`.

### Question 1: Cost vs. Star Level
*[Tableau heatmap: cost × star level, colored by avg placement, filtered to one level]*

- At level 8, a 1-star 5-cost averages __ vs. __ for a 2-star 4-cost.
- At level 9, ...
- Takeaway:

### Question 2: Stacking 5-Costs
*[Tableau line chart: number of 5-costs vs. avg placement, one line per level]*

- At level 9, going from 0 → 1 → 2 → 3 five-costs moves avg placement from __ → __ → __ → __.
- Takeaway:

### Question 3: Overrated & Underrated 5-Costs
*[Tableau scatter: play rate vs. performance at the same level, one dot per unit]*

- Most overrated (high play rate, worse than same-level average):
- Most underrated:
- Did the pattern hold across all 5 sets?

## Limitations
- **Final boards only.** The API shows what each player ended with, not what they held mid-game or what they were planning.
- **Sample bias.** Older sets were sampled through players who are high-ranked *today*, so those games may include some lower-rank matches.
- **One region.** NA only. Other regions may play differently.
- **Balance changes.** Each set has about 8 patches, and a unit's strength can change between them.

## How to Run
See [step-by-step instructions](#step-by-step-setup) below. Short version:
```bash
pip install -r requirements.txt
python scripts/01_pull_data.py      # ~1.5-2 hours, safe to stop and restart
python scripts/02_build_database.py
python scripts/03_run_queries.py
```

## Project Structure
```
tft-5cost-analysis/
├── scripts/
│   ├── 01_pull_data.py        # Riot API -> data/raw/ (JSON)
│   ├── 02_build_database.py   # JSON -> data/clean/*.csv + data/tft.db
│   └── 03_run_queries.py      # sql/*.sql -> output/*.csv
├── sql/
│   ├── 00_data_check.sql
│   ├── 01_unit_cost_check.sql
│   ├── q1_cost_vs_star_level.sql
│   ├── q2_five_cost_stacking.sql
│   └── q3_overrated_five_costs.sql
├── data/clean/                # cleaned tables (CSV)
├── output/                    # query results used in Tableau
└── docs/TABLEAU_GUIDE.md
```

## Step-by-Step Setup

**1. Get a Riot API key (free)**
1. Go to https://developer.riotgames.com and sign in with your Riot account.
2. On the dashboard, find **Development API Key** and click **Regenerate** if it says expired.
3. Copy the key (starts with `RGAPI-`). It expires every 24 hours.

**2. Set up the project (Mac terminal)**
```bash
cd ~/Desktop/tft-5cost-analysis
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
open -e .env        # paste your key after RIOT_API_KEY= and save
```
On Windows, use `venv\Scripts\activate` and `copy .env.example .env`.

**3. Pull the data**
```bash
caffeinate -i python scripts/01_pull_data.py
```
`caffeinate -i` keeps a Mac awake while the script runs. If it stops or your key expires, get a new key, update `.env` and run the same command again. It picks up where it left off.

**4. Build the database and run the queries**
```bash
python scripts/02_build_database.py
python scripts/03_run_queries.py
```
Check `output/00_data_check.csv` (avg placement should be exactly 4.5) and `output/01_unit_cost_check.csv` (the 5-cost list for each set should match the real 5-costs).

**5. (Optional) Run the SQL yourself**
Install [DB Browser for SQLite](https://sqlitebrowser.org/), open `data/tft.db`, and paste any file from `sql/` into the **Execute SQL** tab.

**6. Build the visuals:** follow [docs/TABLEAU_GUIDE.md](docs/TABLEAU_GUIDE.md).

---
*This project isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games and all associated properties are trademarks or registered trademarks of Riot Games, Inc.*
