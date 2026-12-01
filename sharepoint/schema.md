# SharePoint list schema

Create a blank list of your choice, such as **FPL Window Leaderboard**. Keep the built-in `Title` column and use the names below exactly when creating the custom columns. Set the Number columns to zero decimal places. Keep SharePoint's automatic `ID` column available because the flow uses it for updates. [Create a SharePoint list column](https://support.microsoft.com/en-us/sharepoint/lists/data-and-lists/create-a-column-in-a-list-or-library)

| Internal name | SharePoint type | Use |
| --- | --- | --- |
| `Title` | Single line of text | Display title for a team or state row |
| `WindowKey` | Single line of text | Stable key for one league, window, and manager or state row |
| `LeagueID` | Number | FPL classic league ID |
| `ManagerID` | Number | FPL entry ID, or `0` on a state row |
| `ManagerName` | Single line of text | Manager display name |
| `TeamName` | Single line of text | FPL entry name |
| `WindowStartGW` | Number | Inclusive gameweek at the start of the window |
| `WindowEndGW` | Number | Latest gameweek processed for that row |
| `WindowPoints` | Number | Difference between ending and previous cumulative points |
| `WindowRank` | Number | Manager rank, or `0` for unannounced and `1` for announced on state rows |
| `CumulativePoints` | Number | Cumulative FPL points at `WindowEndGW` |
| `PreviousCumulativePoints` | Number | Cumulative FPL points before the window |
| `LastUpdated` | Date and time | Time the flow last wrote the row, generated in UTC |
| `WindowTransfers` | Number | Transfers counted for the tiebreaker |

Enable **Enforce unique values** for `WindowKey`. Index `LeagueID` and `WindowStartGW` when the list grows. A view filtered to `ManagerID` greater than zero shows manager scores without state rows. [SharePoint index settings](https://support.microsoft.com/en-us/sharepoint/data-and-lists/add-an-index-to-a-list-or-library-column)

Manager row keys use `{leagueId}-GW{windowStart}-{managerId}`. State row keys use `{leagueId}-GW{windowStart}-STATE`. State rows record progress and whether the winners card was sent. See the [fictional sample rows](../examples/leaderboard.sample.csv) for both record types.
