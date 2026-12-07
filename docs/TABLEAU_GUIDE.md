# Tableau Guide

These steps use **Tableau Public** (free desktop app). Every chart reads one CSV from `output/`.

**Read this first:** avg placement is "lower is better" (1st place = 1). Each chart below flips its placement axis so that **up = better**.

---

## Chart 1: Cost vs. Star Level (heatmap)
**File:** `output/q1_cost_vs_star_level.csv`

1. Open Tableau Public, then **Connect → To a File → Text file** and pick the CSV. Click **Sheet 1**.
2. In the Data pane, right-click **Cost** → **Convert to Dimension**. Do the same for **Star Level** and **Player Level**.
3. Drag **Cost** to **Columns** and **Star Level** to **Rows**.
4. Drag **Avg Placement** onto **Color** in the Marks card. Click its dropdown → **Measure → Average**.
5. Drag **Avg Placement** onto **Label** too (also set to Average).
6. Change the Marks type dropdown from Automatic to **Square**.
7. Drag **Set Label** to **Filters** and pick **All Sets**. Right-click the filter → **Show Filter**, then on the filter card choose **Single Value (dropdown)**.
8. Do the same with **Player Level**: add it as a filter, show it, set it to **Single Value (dropdown)** and pick **8**.
9. Click **Color → Edit Colors**, choose **Red-Green Diverging** and check **Reversed** so low (good) placements are green.
10. Rename the sheet *"Cost vs. Star Level"*. Title: *"At the same level, what's a unit worth?"*

**What to look for:** compare the 5-cost 1-star cell against the 4-cost 2-star cell. Then switch the level filter to 9.

---

## Chart 2: Does Stacking 5-Costs Pay Off? (line chart)
**File:** `output/q2_five_cost_stacking.csv`

1. **Data → New Data Source → Text file** and pick the CSV. Open a new sheet.
2. Right-click **Player Level** → **Convert to Dimension**.
3. Drag **Five Cost Count** to **Columns** and **Avg Placement** to **Rows** (set it to **Average**).
4. Drag **Player Level** onto **Color**. You'll get one line per level.
5. Change the Marks type to **Line**, then drag **Avg Placement** onto **Label**.
6. Right-click the vertical axis → **Edit Axis** → check **Reversed** and uncheck **Include zero**.
7. Add **Set Label** as a single-value filter and start on **All Sets**.
8. Title: *"Each extra 5-cost: how much does it help?"*

**What to look for:** a line that flattens or turns down means diminishing returns. Also compare the levels with each other.

---

## Chart 3: Overrated vs. Underrated 5-Costs (scatter plot)
**File:** `output/q3_overrated_five_costs.csv`

1. Add the CSV as a new data source and open a new sheet.
2. Drag **Play Rate Pct** to **Columns** and **Vs Same Level** to **Rows** (set both to **Average**).
3. Drag **Unit Name** onto **Detail** and onto **Label**.
4. Right-click the vertical axis → **Edit Axis** → check **Reversed** (up = better than same-level average).
5. Add **Set Label** as a single-value filter and pick **Set 18**.
6. Open the **Analytics** tab (next to Data) and drag **Average Line** onto the chart → **Table**. This adds lines that split the chart into quadrants.
7. Right-click the vertical axis → **Add Reference Line** → **Value: Constant = 0**, Label: *"Same-level average"*.
8. Add text annotations (right-click a blank area → **Annotate → Area**) for each quadrant:
   - top-right: **Popular & strong**
   - bottom-right: **Overrated** (played a lot, underperforms)
   - top-left: **Underrated** (rarely played, performs well)
   - bottom-left: **Rightly ignored**
9. Title: *"Which 5-costs are worth chasing?"*

**What to look for:** units in the bottom-right are the overrated ones. Flip through each set to see if the pattern repeats.

---

## Dashboard & Publishing
1. Click **New Dashboard** (bottom bar). Set the size to **Automatic**.
2. Drag the three sheets in: Chart 1 and Chart 2 side by side on top, Chart 3 across the bottom.
3. Add a **Text** object at the top: *"Are 5-Costs Overrated? Ranked NA Challenger/GM/Master games, TFT Sets 14–18."*
4. **File → Save to Tableau Public**. Copy the public link into the README and your portfolio site.
5. For the README images, go to each sheet and use **Worksheet → Export → Image**, save into a new `images/` folder, then replace the *[Tableau ...]* placeholders in the README with `![chart](images/chart1.png)`.
