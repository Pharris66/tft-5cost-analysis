-- data check: which units landed in each cost bucket?
-- skim the 5-cost list for each set and make sure it matches what you remember.
select
    m.set_number,
    u.cost,
    count(distinct u.unit_name) as num_units,
    group_concat(distinct u.unit_name) as unit_names
from units as u
join players as p
    on p.player_id = u.player_id
join matches as m
    on m.match_id = p.match_id
where u.cost is not null
group by m.set_number, u.cost
order by m.set_number, u.cost;
