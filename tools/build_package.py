"""Build a Power Automate legacy import ZIP from the tracked workflow."""

import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
FLOW_DIR = ROOT / "power-automate"
DISPLAY_NAME = "FPL Window Leaderboard"
FLOW_TYPE = "Microsoft.Flow/flows"
PROVIDERS = "/providers/Microsoft.PowerApps/apis/"
CONNECTORS = {
    "shared_sharepointonline": (
        "SharePoint",
        "https://static.powerapps.com/resource/ppcr/2026-11-05/1.2.3961.20/sharepointonline/icon.png",
        "shared-sharepointonl",
    ),
    "shared_teams": (
        "Microsoft Teams",
        "https://static.powerapps.com/resource/ppcr/releases/v1.0.1835/1.0.1835.5120/teams/icon.png",
        "shared-teams",
    ),
}


def template_id(label):
    return str(uuid5(NAMESPACE_URL, f"urn:fpl-window-leaderboard:template:{label}"))


def write_json(archive, path, value):
    entry = ZipInfo(path, date_time=(2026, 1, 1, 0, 0, 0))
    entry.compress_type = ZIP_DEFLATED
    archive.writestr(entry, json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def build():
    flow_id = template_id("flow")
    asset_id = template_id("flow-asset")
    assets = f"{FLOW_TYPE}/{asset_id}"
    definition = json.loads((FLOW_DIR / "definition.json").read_text(encoding="utf-8"))
    flow_resource = {
        "type": FLOW_TYPE,
        "suggestedCreationType": "New",
        "creationType": "Existing, New, Update",
        "details": {"displayName": DISPLAY_NAME},
        "configurableBy": "User",
        "hierarchy": "Root",
        "dependsOn": [],
    }
    resources = {asset_id: flow_resource}
    api_map, connection_map, references = {}, {}, {}
    for connector, (label, icon, connection_prefix) in CONNECTORS.items():
        api_id = template_id(connector)
        connection_id = template_id(f"{connector}:connection")
        api_path = PROVIDERS + connector
        details = {"displayName": label, "iconUri": icon}
        api_map[connector] = api_id
        connection_map[connector] = connection_id
        flow_resource["dependsOn"].extend((api_id, connection_id))
        resources[api_id] = {
            "id": api_path,
            "type": "Microsoft.PowerApps/apis",
            "suggestedCreationType": "Existing",
            "details": details,
            "configurableBy": "System",
            "hierarchy": "Child",
            "dependsOn": [],
        }
        resources[connection_id] = {
            "type": "Microsoft.PowerApps/apis/connections",
            "suggestedCreationType": "Existing",
            "creationType": "Existing",
            "details": details,
            "configurableBy": "User",
            "hierarchy": "Child",
            "dependsOn": [api_id],
        }
        references[connector] = {
            "connectionName": f"{connection_prefix}-{template_id(f'{connector}:reference')}",
            "source": "Embedded",
            "id": api_path,
            "tier": "NotSpecified",
            "apiName": connector.removeprefix("shared_"),
            "isProcessSimpleApiReferenceConversionAlreadyDone": False,
        }
    package = {
        "schema": "1.0",
        "details": {
            "displayName": DISPLAY_NAME,
            "description": "Scheduled Fantasy Premier League window standings for SharePoint and Teams.",
            "createdTime": "2026-01-01T00:00:00Z",
            "packageTelemetryId": template_id("package"),
            "creator": "FPL Power Automate contributors",
            "sourceEnvironment": "Template",
        },
        "resources": resources,
    }
    envelope = {
        "name": flow_id,
        "id": f"/providers/{FLOW_TYPE}/{flow_id}",
        "type": FLOW_TYPE,
        "properties": {
            "apiId": PROVIDERS + "shared_logicflows",
            "displayName": DISPLAY_NAME,
            "definition": definition,
            "connectionReferences": references,
            "flowFailureAlertSubscribed": True,
            "isManaged": False,
        },
    }
    target = FLOW_DIR / "fpl-window-leaderboard.zip"
    with ZipFile(target, "w") as archive:
        write_json(archive, "manifest.json", package)
        write_json(archive, f"{FLOW_TYPE}/manifest.json", {
            "packageSchemaVersion": "1.0", "flowAssets": {"assetPaths": [asset_id]},
        })
        write_json(archive, f"{assets}/definition.json", envelope)
        write_json(archive, f"{assets}/apisMap.json", api_map)
        write_json(archive, f"{assets}/connectionsMap.json", connection_map)
    print(target.relative_to(ROOT))


if __name__ == "__main__":
    build()
