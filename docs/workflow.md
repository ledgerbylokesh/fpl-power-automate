# FPL API and scoring

The flow uses GET requests against `https://fantasy.premierleague.com/api/`. The endpoint shapes below describe the fields the workflow reads. They can change as the Fantasy Premier League website evolves. [FPL game site](https://fantasy.premierleague.com/)

| Path | Fields used |
| --- | --- |
| `bootstrap-static/` | `events[].id`, `events[].finished`, and `teams[].short_name` |
| `leagues-classic/{leagueId}/standings/?page_standings={page}` | `standings.has_next` and `standings.results[]` fields `entry`, `player_name`, and `entry_name` |
| `entry/{entryId}/history/` | `current[]` fields `event`, `total_points`, `points`, and `event_transfers_cost`. Also `chips[]` fields `name` and `event`. |
| `entry/{entryId}/transfers/` | Transfer `event` |
| `fixtures/` | `code`, `event`, `finished`, `team_h`, and `team_a` |

## Window calculation

1. Take the last gameweek marked finished in the FPL event list, which the flow expects in gameweek order. Score it when it is newer than the latest stored state and within GW1–36. An empty list uses a baseline of zero for a fresh deployment.
2. Compute the start as `4 × floor((finished gameweek − 1) / 4) + 1`. The window closes at the start plus three. The supplied scoring cutoff yields nine four-gameweek windows.
3. Subtract cumulative points immediately before the window from cumulative points at its latest finished gameweek. The gameweek detail line uses `points − event_transfers_cost` for each completed gameweek in the window.
4. Count transfer records in the window except those made in a gameweek when that manager played Wildcard or Free Hit.
5. Rank each manager as one plus the count of managers with more window points or with the same points and fewer counted transfers. Exact ties share a rank and leave gaps. A winners card includes every row ranked 1–5, so it can include more than five managers.

In the [fictional sample](../examples/leaderboard.sample.csv), Demo Manager A scores `667 − 475 = 192`. Managers A and B tie on points and transfers, so both rank first. Manager C also scores 192 but uses one extra transfer, so ranks third.

## Fixture holds and state

The existing fixture heuristic estimates the original gameweek from groups of ten consecutive fixture codes, starting from the smallest code in the response. A fixture counts as pending when it is unfinished and its assigned gameweek differs from the estimated original gameweek. Winner announcements for affected windows are held. On later runs, the flow checks held windows before deciding whether there is a new gameweek to score.

FPL posts points in the currently assigned gameweek. Once a hold clears, the flow announces the previously stored standings for the held window. Review the fixture-code and team-order assumptions if FPL changes its response or a delay produces surprising results.

## Operational limits

- League standings pagination stops when FPL returns `has_next = false`, subject to the workflow's 60-iteration and one-hour limits. Gameweek scoring adds two HTTP requests per manager. Use a small league and inspect run history for throttling or partial results.
- Historical cards only use the first 500 prior score rows. Held winner lookup is limited to 20 rows. Teams posts are limited to approximately 28 KB, so large leagues or a long history can outgrow the card. [Microsoft Teams connector limits](https://learn.microsoft.com/en-us/connectors/teams/)
- Score rows use a stable key. A failed run can leave written rows before the state row is saved. If a Teams post succeeds and the later state write fails, a retry can resend that post. Check run history before retrying.
- Before starting a new season, reset the SharePoint destination or use a separate list. This project tracks the current season's gameweeks and does not rebuild historical standings.
