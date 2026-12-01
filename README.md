# FPL Window Leaderboard for Power Automate

Run a Fantasy Premier League mini-league competition in four-gameweek windows. A scheduled Power Automate cloud flow reads the FPL website's JSON endpoints, calculates the window standings, stores them in SharePoint, and posts interactive Adaptive Cards to a Microsoft Teams group chat.

- Scores use the change in cumulative FPL points over each window. Fewer transfers break points ties, with Wildcard and Free Hit transfers excluded.
- The Teams card shows rank movement and expands to reveal gameweek scores and past windows. A separate winners card appears when a window closes.
- A postponed fixture can hold the winners announcement. Its points still count in the gameweek FPL assigns it to.

```mermaid
flowchart LR
    Schedule[Daily recurrence] --> FPL[FPL JSON endpoints]
    FPL --> Rank[Score and rank managers]
    Rank --> SP[(SharePoint scores and state)]
    SP --> Teams[Teams leaderboard and winners]
    Teams --> State[Record processed gameweek]
    State --> SP
```

## Quick start

1. Create a blank SharePoint list using the [column schema](sharepoint/schema.md). Use a test site and a test Teams group chat for the first run.
2. Download the [Power Automate package](power-automate/fpl-window-leaderboard.zip?raw=1) and select **Import > Import Package (Legacy)** in Power Automate. Create a new flow and select your own SharePoint and Teams connections.
3. Set your classic league ID, reselect the SharePoint list and Teams group chat in the connector actions, and choose your schedule. The [deployment guide](docs/deployment.md) lists every action to configure.
4. Run Flow Checker, test against the test list and chat, then enable the schedule for your intended destinations.

You need access to a Power Automate environment that permits the premium **HTTP** action, a classic FPL league that is reachable from that environment, a SharePoint list you can write to, and a Teams group chat where the Workflows app can post. [Power Automate licensing](https://learn.microsoft.com/en-us/power-platform/admin/power-automate-licensing/types) · [Teams connector requirements](https://learn.microsoft.com/en-us/connectors/teams/)

## Repository contents

| File | Purpose |
| --- | --- |
| [Power Automate import ZIP](power-automate/fpl-window-leaderboard.zip?raw=1) | Legacy template with deployment placeholders |
| [Workflow definition](power-automate/definition.json) | Readable Power Automate actions and expressions |
| [SharePoint schema](sharepoint/schema.md) | Column names, types, and state-row conventions |
| [Sample leaderboard](examples/leaderboard.sample.csv) | Fictional scores, names, IDs, and a state row |
| [API and scoring reference](docs/workflow.md) | FPL endpoint shapes, calculations, and operational limits |

To rebuild the import ZIP from the tracked JSON, run `python tools/build_package.py` using Python 3.9 or later. The build uses the standard library. The ZIP was checked locally for package structure, references, and placeholders. Validate the import and first run in your Power Automate environment.

## License

The workflow, documentation, and synthetic examples are available under the [MIT License](LICENSE). This is an independent integration. Fantasy Premier League, SharePoint, Teams, and their services remain subject to their respective terms.
