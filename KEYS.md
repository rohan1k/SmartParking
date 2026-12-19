# Local keys file

This repository is public. Real credentials must stay in a private `.env` file that is listed in `.gitignore` and is never committed.

Each Arduino sketch lives in its own folder named after the `.ino` file, so the Arduino IDE can compile one sketch at a time:

- `PIR/PIR.ino`
- `park2/park2.ino`
- `parking_firebase_nodemcu/parking_firebase_nodemcu.ino`

## Create the local keys file

1. Copy the template:

   ```bash
   cp .env.example .env
   ```

2. Open `.env` and replace every placeholder with the real value for that name.

3. Generate the files the sketch and the web page read:

   ```bash
   python3 scripts/generate_keys.py
   ```

   That writes two local files, both gitignored:

   - `parking_firebase_nodemcu/secrets.h` — included by `parking_firebase_nodemcu/parking_firebase_nodemcu.ino` at compile time. Arduino sketches cannot read a `.env` file directly, and `#include "secrets.h"` looks in the sketch folder.
   - `firebase-config.js` — loaded by `com web code.txt` in the browser. A static page cannot read a `.env` file from disk. Keep this generated file in the repository root next to the web page.

4. Open `parking_firebase_nodemcu/parking_firebase_nodemcu.ino` in the Arduino IDE, then compile and upload that sketch. Open `com web code.txt` from the repository root so the page can load `firebase-config.js`.

Re-run `python3 scripts/generate_keys.py` after any change to `.env`.

## What belongs in `.env`

| Name | Used by |
| --- | --- |
| `FIREBASE_HOST` | NodeMCU sketch |
| `FIREBASE_AUTH` | NodeMCU sketch |
| `WIFI_SSID` | NodeMCU sketch |
| `WIFI_PASSWORD` | NodeMCU sketch |
| `FIREBASE_API_KEY` | Browser page |
| `FIREBASE_AUTH_DOMAIN` | Browser page |
| `FIREBASE_DATABASE_URL` | Browser page |
| `FIREBASE_STORAGE_BUCKET` | Browser page |

## Limits

Removing credential values from the current source files does not remove them from earlier Git history. Anyone who can read old commits can still see the previous values. Rotate the Firebase database secret, Wi-Fi password, and Firebase web API key if those values were exposed.

The browser page still has to receive the Firebase web config, including the web API key, in order to talk to Firebase. Values shipped to the browser cannot be hidden from visitors. Keep Firebase security rules tight, and restrict the web API key in the Firebase / Google Cloud console.
