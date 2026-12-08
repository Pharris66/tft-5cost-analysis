-- question 3: which individual 5-cost units are overrated or underrated?
--   play rate         = % of late-game boards that ended with the unit (how much players trust it)
--   avg placement     = how those boards actually finished (lower = better)
--   vs_same_level     = how much better/worse than a typical board at the SAME level
--                       (negative = better). this matters because level 10 players hold
--                       more 5-costs, so without it every 5-cost looks great.
-- boards that finished at level 8+. set 18 is left out (its 5-costs couldn't be identified).
-- units change every set, so compare within a set.

with late_boards as (
    select
        p.player_id,
        p.placement,
        p.level,
        m.set_number
    from players as p
    join matches as m
        on m.match_id = p.match_id
    where p.level >= 8
      and m.set_number between 14 and 17
),

-- typical placement for each level in each set
level_avgs as (
    select
        set_number,
        level,
        avg(placement) as level_avg_placement
    from late_boards
    group by set_number, level
),

set_totals as (
    select
        set_number,
        count(*) as total_boards
    from late_boards
    group by set_number
),

-- distinct so a board holding two copies of the same unit only counts once
five_cost_boards as (
    select distinct
        lb.set_number,
        lb.player_id,
        lb.placement,
        lb.level,
        u.unit_name
    from late_boards as lb
    join units as u
        on u.player_id = lb.player_id
    where u.cost = 5
)

select
    'Set ' || f.set_number as set_label,
    f.unit_name,
    count(*) as boards_with_unit,
    round(100.0 * count(*) / t.total_boards, 1) as play_rate_pct,
    round(avg(f.placement), 2) as avg_placement,
    round(avg(f.placement - la.level_avg_placement), 2) as vs_same_level
from five_cost_boards as f
join level_avgs as la
    on la.set_number = f.set_number
   and la.level = f.level
join set_totals as t
    on t.set_number = f.set_number
group by f.set_number, f.unit_name, t.total_boards
having count(*) >= 30
order by f.set_number, vs_same_level;
