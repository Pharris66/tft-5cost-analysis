-- question 1: at the same player level, is a higher-cost unit worth more than a higher star level?
-- example: at level 8, does a 1-star 5-cost help more than a 2-star 4-cost?
--
-- one row per unit on a final board. lower avg placement = better (4.5 is average).
-- we group by player level so a level 9 player isn't compared to a level 7 player.
-- set 18 is left out: its 5-cost units use a new format and couldn't be identified.

with unit_rows as (
    select
        'Set ' || m.set_number as set_label,
        p.level,
        u.cost,
        u.star_level,
        p.placement
    from units as u
    join players as p
        on p.player_id = u.player_id
    join matches as m
        on m.match_id = p.match_id
    where u.cost is not null
      and p.level between 7 and 10
      and m.set_number between 14 and 17
),

-- stack a copy of every row labeled 'All Sets' so tableau can show the combined view
all_rows as (
    select * from unit_rows
    union all
    select 'All Sets', level, cost, star_level, placement from unit_rows
)

select
    set_label,
    level as player_level,
    cost,
    star_level,
    cost || '-cost ' || star_level || '-star' as unit_tier,
    count(*) as units_played,
    round(avg(placement), 2) as avg_placement,
    round(100.0 * avg(case when placement <= 4 then 1 else 0 end), 1) as top4_pct
from all_rows
group by set_label, level, cost, star_level
having count(*) >= 30
order by set_label, player_level, avg_placement;
