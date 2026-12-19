#!/usr/bin/env python3
"""Generate local Arduino and browser key files from the private .env file."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT / ".env"
# Arduino IDE compiles a sketch from its own folder, so secrets.h must sit
# next to parking_firebase_nodemcu.ino for #include "secrets.h" to resolve.
NODEMCU_SKETCH_DIR = ROOT / "parking_firebase_nodemcu"
SECRETS_H_PATH = NODEMCU_SKETCH_DIR / "secrets.h"
# The web page stays in the repository root and loads firebase-config.js from there.
FIREBASE_CONFIG_JS_PATH = ROOT / "firebase-config.js"

ARDUINO_KEYS = (
    "FIREBASE_HOST",
    "FIREBASE_AUTH",
    "WIFI_SSID",
    "WIFI_PASSWORD",
)
BROWSER_KEYS = (
    "FIREBASE_API_KEY",
    "FIREBASE_AUTH_DOMAIN",
    "FIREBASE_DATABASE_URL",
    "FIREBASE_STORAGE_BUCKET",
)
REQUIRED_KEYS = ARDUINO_KEYS + BROWSER_KEYS


def parse_env(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for line_number, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ValueError(f"{path.name}:{line_number}: expected KEY=VALUE")
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
            value = value[1:-1]
        values[key] = value
    return values


def c_string(value: str) -> str:
    escaped = (
        value.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
    )
    return f'"{escaped}"'


def write_secrets_h(values: dict[str, str]) -> None:
    lines = [
        "// Generated from .env by scripts/generate_keys.py. Do not commit.",
        "#pragma once",
        "",
    ]
    for key in ARDUINO_KEYS:
        lines.append(f"#define {key} {c_string(values[key])}")
    lines.append("")
    NODEMCU_SKETCH_DIR.mkdir(parents=True, exist_ok=True)
    SECRETS_H_PATH.write_text("\n".join(lines), encoding="utf-8")


def write_firebase_config_js(values: dict[str, str]) -> None:
    config = {
        "apiKey": values["FIREBASE_API_KEY"],
        "authDomain": values["FIREBASE_AUTH_DOMAIN"],
        "databaseURL": values["FIREBASE_DATABASE_URL"],
        "storageBucket": values["FIREBASE_STORAGE_BUCKET"],
    }
    contents = (
        "// Generated from .env by scripts/generate_keys.py. Do not commit.\n"
        f"var firebaseConfig = {json.dumps(config, indent=2)};\n"
    )
    FIREBASE_CONFIG_JS_PATH.write_text(contents, encoding="utf-8")


def main() -> int:
    if not ENV_PATH.is_file():
        print("Missing .env. Copy .env.example to .env and fill in the values.", file=sys.stderr)
        return 1

    try:
        values = parse_env(ENV_PATH)
    except ValueError as error:
        print(str(error), file=sys.stderr)
        return 1

    missing = [key for key in REQUIRED_KEYS if not values.get(key)]
    if missing:
        print("Missing values in .env: " + ", ".join(missing), file=sys.stderr)
        return 1

    write_secrets_h(values)
    write_firebase_config_js(values)
    print("Wrote parking_firebase_nodemcu/secrets.h and firebase-config.js from .env")
    return 0


if __name__ == "__main__":
    sys.exit(main())
