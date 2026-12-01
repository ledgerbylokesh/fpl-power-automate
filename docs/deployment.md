# Deploy and test the flow

## 1. Set up SharePoint and Teams

Create a blank SharePoint list with the [14 columns used by the flow](../sharepoint/schema.md). Use the exact names so SharePoint assigns the expected internal field names. Start with an empty list. The sample CSV illustrates stored rows and is available for inspection or import into a separate demo list.

Create or choose a test Teams group chat. The flow posts as **Flow bot**, so the Teams connection must be able to access the chat and the Workflows app must be allowed in the tenant. [Microsoft Teams connector](https://learn.microsoft.com/en-us/connectors/teams/)

## 2. Import as a new flow

Open **My flows** in Power Automate, choose **Import > Import Package (Legacy)**, and upload the [package ZIP](../power-automate/fpl-window-leaderboard.zip?raw=1). Set the flow resource to **Create as new** and map both connection resources to connections in your environment. Open the imported flow in the designer to edit the action settings before running it. [Microsoft's legacy package import guide](https://learn.microsoft.com/en-us/power-automate/export-import-flow-non-solution)

## 3. Configure the actions

| Action | What to set |
| --- | --- |
| `Config_League_ID` | Enter the numeric ID from your FPL classic league standings URL. The shipped value is `0` and the flow stops before making requests until this is set. |
| `Recurrence` | Defaults to 08:00, 12:00, 18:00, and 22:00 daily in India Standard Time. Set a schedule and time zone appropriate for your league. |

Reselect **Site Address** and **List Name** in all nine SharePoint actions. The actions appear by their display names, with spaces in place of underscores in some designers.

| Location | Actions |
| --- | --- |
| Main flow | `Get_items`, `Get_Past_Rows` |
| `Apply_to_each_RankedScore` | `SP_Get_Existing_Record`, `Update_item`, `Create_item` |
| `Apply_to_each_Held_Window` | `Get_Held_Winners`, `Update_Held_State` |
| `Condition_State_Upsert` | `Update_State`, `Create_State` |

Reselect **Group chat** and the recipient in `Post_card_in_a_chat_or_channel`, `Post_Winners`, and `Post_Held_Winner`. Leave the existing dynamic **Message** expressions in place. After reselecting a SharePoint list, compare write mappings with the [tracked definition](../power-automate/definition.json) if the designer drops a field.

Keep **Apply to each** concurrency off for loops that write to shared variables. Avoid overlapping flow runs. If schedules or manual tests can overlap, set trigger concurrency to one in the designer. [Scheduled cloud flow settings](https://learn.microsoft.com/en-us/power-automate/run-scheduled-tasks)

## 4. Verify the first run

Use a small test league and the test list and chat. In Flow Checker, resolve missing connectors or list fields, then save and use the designer's test controls. For a scheduled test, you can temporarily use a near-term recurrence before restoring your chosen schedule. [Test cloud flows](https://learn.microsoft.com/en-us/power-automate/guidance/coding-guidelines/test-cloud-flows)

| Check | Expected result |
| --- | --- |
| First eligible gameweek | One row per manager in the current window, one state row, and a standings card in Teams |
| Repeat after the same finished gameweek | Existing standings are retained and no new standings card is sent. Previously held winners can still be released. |
| A later gameweek in the same window | Existing manager rows are updated and rank movement compares against their previous stored rank |
| Window end with no pending moved fixture | Winners card shows all ranks up to five, including ties, and the state row is marked announced |
| Window end with a pending moved fixture | Winners hold until the pending fixture is played or returns to its original gameweek |

The workflow scores only the latest finished gameweek per run. A first run or a long outage can skip earlier windows. When the FPL season changes, point the flow at an empty list or archive and clear the old state and standings first. Window keys contain the league and starting gameweek but omit the season.

Keep deployment credentials, tenant and list identifiers, and live league exports in your environment. Treat production SharePoint rows, Teams posts, and run history as records containing participant information.
