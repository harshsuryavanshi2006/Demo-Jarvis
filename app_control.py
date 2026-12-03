
import subprocess
import os
from pathlib import Path


def open_notepad():
    try:
        subprocess.Popen(["notepad.exe"])
        return "Notepad opened successfully!"
    except Exception as e:
        return f"Error: {e}"


def open_calculator():
    try:
        subprocess.Popen(["calc.exe"])
        return "Calculator opened successfully!"
    except Exception as e:
        return f"Error: {e}"


def open_file_explorer():
    try:
        subprocess.Popen(["explorer.exe"])
        return "File Explorer opened successfully!"
    except Exception as e:
        return f"Error: {e}"


def open_downloads():
    try:
        downloads_path = Path.home() / "Downloads"
        downloads_path.mkdir(exist_ok=True)
        os.startfile(str(downloads_path))
        return "Downloads folder opened successfully!"
    except Exception as e:
        return f"Error: {e}"


def open_windows_settings():
    try:
        os.startfile("ms-settings:")
        return "Windows Settings opened successfully!"
    except Exception as e:
        return f"Error: {e}"


import json
import os
import subprocess
import re
import difflib


def normalize_app_name(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


def launch_any_app(app_name):

    if os.name != "nt":
        return "Dynamic app launching currently requires Windows."

    try:
        # Ask Windows for its registered Start Menu applications.
        command = (
            "Get-StartApps | "
            "Select-Object Name, AppID | "
            "ConvertTo-Json -Compress"
        )

        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            timeout=20
        )

        if result.returncode != 0:
            return "Could not read the Windows application catalogue."

        apps = json.loads(result.stdout)

        if isinstance(apps, dict):
            apps = [apps]

        requested = normalize_app_name(app_name)

        if not requested:
            return "No application name was provided."

        matches = []

        for app in apps:
            name = app.get("Name", "")
            app_id = app.get("AppID", "")

            if not name or not app_id:
                continue

            normalized = normalize_app_name(name)

            if normalized == requested:
                matches.append((1.0, name, app_id))
            elif requested in normalized or normalized in requested:
                matches.append((0.9, name, app_id))
            else:
                score = difflib.SequenceMatcher(
                    None, requested, normalized
                ).ratio()

                if score >= 0.78:
                    matches.append((score, name, app_id))

        if not matches:
            return (
                f"{app_name} was not found in Windows' "
                "registered application list."
            )

        matches.sort(reverse=True)
        score, matched_name, app_id = matches[0]

        # Don't guess if multiple applications have similar names.
        if len(matches) > 1 and matches[1][0] == score:
            return (
                f"Multiple applications match {app_name}. "
                "Please provide a more specific name."
            )

        subprocess.Popen([
            "explorer.exe",
            "shell:AppsFolder\\" + app_id
        ])

        return f"Launching {matched_name}..."

    except Exception as error:
        return f"Application launch error: {error}"
