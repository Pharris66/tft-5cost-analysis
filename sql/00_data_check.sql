-- data check: how much data do we have per set?
-- avg placement should be exactly 4.5 (every game has places 1-8).
select
    m.set_number,
    count(distinct m.match_id) as matches,
    count(p.player_id) as boards,
    round(avg(p.placement), 2) as avg_placement,
    min(m.game_date) as first_game,
    max(m.game_date) as last_game
from matches as m
join players as p
    on p.match_id = m.match_id
group by m.set_number
order by m.set_number;
