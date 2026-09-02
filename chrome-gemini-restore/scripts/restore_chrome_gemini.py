#!/usr/bin/env python3
"""Restore Chrome Gemini/Glic eligibility flags in macOS Chrome Local State."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any


LOCAL_STATE = Path.home() / "Library/Application Support/Google/Chrome/Local State"
DEFAULT_COUNTRY = "us"
GEMINI_FLAGS = [
    "glic@1",
    "glic-fre@1",
    "glic-side-panel@1",
    "glic-entrypoint-variations@1",
    "glic-actor@1",
]


def chrome_is_running() -> bool:
    return subprocess.run(
        ["pgrep", "-x", "Google Chrome"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    ).returncode == 0


def read_local_state(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except PermissionError as exc:
        raise SystemExit(
            "macOS denied access to Chrome Local State.\n"
            "Grant Full Disk Access to Terminal or Codex, then retry."
        ) from exc
    except FileNotFoundError as exc:
        raise SystemExit(f"Chrome Local State was not found: {path}") from exc


def walk_glic_eligibility(node: Any) -> int:
    changed = 0
    if isinstance(node, dict):
        for key, value in list(node.items()):
            if key == "is_glic_eligible":
                if value is not True:
                    node[key] = True
                    changed += 1
            else:
                changed += walk_glic_eligibility(value)
    elif isinstance(node, list):
        for value in node:
            changed += walk_glic_eligibility(value)
    return changed


def ensure_profile_eligibility(data: dict[str, Any]) -> int:
    changed = 0
    info_cache = data.get("profile", {}).get("info_cache", {})
    if not isinstance(info_cache, dict):
        return 0

    for profile in info_cache.values():
        if isinstance(profile, dict) and profile.get("is_glic_eligible") is not True:
            profile["is_glic_eligible"] = True
            changed += 1
    return changed


def set_country(data: dict[str, Any], country: str) -> list[str]:
    changes: list[str] = []
    if data.get("variations_country") != country:
        data["variations_country"] = country
        changes.append(f"variations_country={country}")

    consistency = data.get("variations_permanent_consistency_country")
    if isinstance(consistency, list) and consistency:
        if len(consistency) == 1:
            consistency.append(country)
        else:
            consistency[-1] = country
        data["variations_permanent_consistency_country"] = consistency
    else:
        data["variations_permanent_consistency_country"] = ["0", country]
    changes.append(f"variations_permanent_consistency_country={country}")
    return changes


def ensure_flags(data: dict[str, Any]) -> list[str]:
    browser = data.setdefault("browser", {})
    if not isinstance(browser, dict):
        data["browser"] = {}
        browser = data["browser"]

    experiments = browser.setdefault("enabled_labs_experiments", [])
    if not isinstance(experiments, list):
        experiments = []
        browser["enabled_labs_experiments"] = experiments

    desired = {flag.split("@", 1)[0]: flag for flag in GEMINI_FLAGS}
    seen = set()
    normalized = []
    changes = []

    for current in experiments:
        current_text = str(current)
        name = current_text.split("@", 1)[0]
        target = desired.get(name)
        if target is None:
            normalized.append(current)
            continue

        if name in seen:
            changes.append(f"removed duplicate {current_text}")
            continue

        normalized.append(target)
        seen.add(name)
        if current_text != target:
            changes.append(f"{current_text}->{target}")

    for name, target in desired.items():
        if name not in seen:
            normalized.append(target)
            changes.append(f"added {target}")

    browser["enabled_labs_experiments"] = normalized
    return changes


def summarize(data: dict[str, Any]) -> dict[str, Any]:
    eligibility_paths = []

    def walk(node: Any, path: str = "") -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                next_path = f"{path}.{key}" if path else key
                if key == "is_glic_eligible":
                    eligibility_paths.append({"path": next_path, "value": value})
                else:
                    walk(value, next_path)
        elif isinstance(node, list):
            for index, value in enumerate(node):
                walk(value, f"{path}[{index}]")

    walk(data)
    experiments = data.get("browser", {}).get("enabled_labs_experiments", [])
    return {
        "local_state": str(LOCAL_STATE),
        "variations_country": data.get("variations_country"),
        "variations_permanent_consistency_country": data.get(
            "variations_permanent_consistency_country"
        ),
        "is_glic_eligible": eligibility_paths,
        "glic_flags": [
            flag for flag in experiments if "glic" in str(flag).lower()
        ]
        if isinstance(experiments, list)
        else [],
    }


def write_local_state(path: Path, data: dict[str, Any], backup: Path) -> None:
    tmp = path.with_name(f"{path.name}.tmp-gemini-{dt.datetime.now():%Y%m%d-%H%M%S}")
    tmp.write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    shutil.copystat(path, tmp, follow_symlinks=True)
    os.replace(tmp, path)
    shutil.copystat(backup, path, follow_symlinks=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Restore the Gemini/Glic entry point in macOS Google Chrome."
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Print current Gemini/Glic-related Local State fields without modifying Chrome.",
    )
    parser.add_argument(
        "--country",
        default=DEFAULT_COUNTRY,
        help="Variation country code to write. Defaults to 'us'.",
    )
    parser.add_argument(
        "--local-state",
        default=str(LOCAL_STATE),
        help="Override the Chrome Local State path for testing.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    path = Path(args.local_state).expanduser()
    data = read_local_state(path)

    if args.status:
        print(json.dumps(summarize(data), ensure_ascii=False, indent=2))
        return 0

    if chrome_is_running():
        print("Google Chrome is running. Quit Chrome completely, then run this again.")
        return 2

    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = path.with_name(f"{path.name}.backup-before-gemini-{stamp}")
    shutil.copy2(path, backup)

    changes = set_country(data, args.country)
    eligibility_changes = walk_glic_eligibility(data)
    eligibility_changes += ensure_profile_eligibility(data)
    changes.append(f"is_glic_eligible=true x{eligibility_changes}")

    flag_changes = ensure_flags(data)
    if flag_changes:
        changes.append("enabled_labs_experiments: " + ", ".join(flag_changes))
    else:
        changes.append("enabled_labs_experiments already enabled glic flags")

    write_local_state(path, data, backup)

    print(f"Backup: {backup}")
    print("Updated: " + "; ".join(changes))
    print("Reopen Chrome, check chrome://flags/#glic, and relaunch if prompted.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
