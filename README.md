# Are 5-Costs Overrated in Teamfight Tactics?

**[Open the interactive dashboard](https://pharris66.github.io/tft-dashboard.html)** · Python · SQL · Riot Games API

By Patrick Harris

## Overview

In Teamfight Tactics, 5-cost champions are the rarest and most expensive units in the shop. They often provide some sort of substantial advantage, so players often go out of their way to level up and roll to find them. This project uses ranked match data from four TFT sets to test whether 5-costs are actually worth the gold investment of leveling up, or whether players are overpaying for them.

**Short answer:** a 5-cost is only worth it once it's 2-star. At level 9, boards with a 1-star 5-cost finished about a full place worse than boards with a 2-star 4-cost, and no better than boards with a 1-star 1-cost.

## Questions

1. At the same player level, is a higher-cost unit worth more than a higher star level?
2. Does adding more 5-costs to a board keep helping?
3. Which individual 5-costs are overrated, and which are worth chasing?

## Data

I pulled ranked games from the Riot Games API for North American players ranked Master and above, about 600 games from each set. The analysis covers Sets 14 to 17: 2,427 games and 19,416 final boards.

A second script flattens Riot's nested JSON into three tables (`matches`, `players`, `units`), keeps only ranked games, converts Riot's rarity code into gold cost, and swaps player IDs for anonymous keys.

I also pulled Set 18 but left it out. Riot changed how that set's units are stored, and its 5-costs couldn't be identified.

## Method

The obvious approach, comparing boards with 5-costs to boards without, gives a misleading answer. You only end a game holding 5-costs if you survived long enough to reach a high level, and those players were already winning. So every comparison here is between boards that finished at the same level.

For Question 3, I only call a unit overrated or underrated when its gap is bigger than random variation would explain for its sample size (about 2 × 2.29 / √n places, where 2.29 is the standard deviation of placement in an 8-player game).

Lower average placement is better. 1st place is 1, and the average is 4.5.

## Findings

### 1. Star level beats cost

![1-star 5-cost vs 2-star 4-cost in every set](images/q1_cost_vs_star.png)

- At level 9, a 2-star 4-cost averaged 3.54 and a 1-star 5-cost averaged 4.64. The 2-star 4-cost won at levels 8 and 9 in all four sets.
- A 1-star 5-cost did about as well as a 1-star 1-cost (4.64 vs 4.60 at level 9).
- Once it's 2-star, the 5-cost is the best 2-star unit at level 9 (3.26).

### 2. Stacking 5-costs only pays off at level 10

![Placement by number of 5-costs](images/q2_stacking.png)

- **Level 8:** more 5-costs went with worse finishes, from 5.23 with none to 5.93 with three.
- **Level 9:** one or two was best (3.67 and 3.72). Four or more dropped to 4.30.
- **Level 10:** the only level where more kept helping, from 2.26 with one to 1.88 with three.

### 3. Most 5-costs don't live up to the price

![Each 5-cost against a typical board at the same level](images/q3_units.png)

- Of 44 five-costs, 19 had a gap bigger than chance. 14 of those did worse than a typical board at the same level, and 5 did better.
- Popularity didn't predict strength. Blitzcrank was Set 17's most-played 5-cost (34% of boards) and finished 0.27 places below average.
- Most overrated: Graves (+0.77) and Vex (+0.69) in Set 17, Twisted Fate (+0.53) in Set 15.
- Worth chasing: Galio (−0.44) and Lucian (−0.21) in Set 16, Jhin (−0.20) in Set 17.

## What I'd take from this

**As a player:** don't bench a 2-star unit for a 1-star 5-cost, fix your board before chasing 5-costs at level 8, and save the full 5-cost board for level 10.

**If I were balancing the game:** 1-star 5-costs need a higher floor, since the first copy of the most expensive unit plays like a 1-cost. The gap between the best and worst 5-cost in a set is also wide. In Set 17, Jhin and Graves finished about a full place apart.

## Limits

- This shows what finished boards looked like. It doesn't prove what would have happened with a different choice.
- The API only shows each player's final board, not what they held mid-game.
- North America only, and older sets were sampled through players who are highly ranked today.

## What's in this repo

- `scripts/` pulls the matches, builds the database and runs the queries, in that order. The pull needs a Riot API key in a `.env` file.
- `sql/` has one query per question, plus two data checks.
- `data/clean/` has the cleaned tables, and `output/` has the query results.

---

This project isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games and all associated properties are trademarks or registered trademarks of Riot Games, Inc.
