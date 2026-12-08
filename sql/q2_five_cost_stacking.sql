-- question 2: does stacking more 5-costs on your board keep paying off?
-- compares boards at the same level (8, 9, 10) by how many 5-cost units they ended with.
-- set 18 is left out: its 5-cost units use a new format and couldn't be identified.
-- one row per board. lower avg placement = better (4.5 is average).

with boards as (
    select
        p.player_id,
        'Set ' || m.set_number as set_label,
        p.level,
        p.placement,
        sum(case when u.cost = 5 then 1 else 0 end) as five_costs
    from players as p
    join matches as m
        on m.match_id = p.match_id
    left join units as u
        on u.player_id = p.player_id
    where p.level between 8 and 10
      and m.set_number between 14 and 17
    group by p.player_id, m.set_number, p.level, p.placement
),

all_boards as (
    select set_label, level, placement, five_costs from boards
    union all
    select 'All Sets', level, placement, five_costs from boards
)

select
    set_label,
    level as player_level,
    case when five_costs >= 4 then '4+' else cast(five_costs as text) end as five_cost_count,
    count(*) as boards,
    round(avg(placement), 2) as avg_placement,
    round(100.0 * avg(case when placement <= 4 then 1 else 0 end), 1) as top4_pct,
    round(100.0 * avg(case when placement = 1 then 1 else 0 end), 1) as win_pct
from all_boards
group by set_label, level, five_cost_count
having count(*) >= 30
order by set_label, player_level, five_cost_count;
