# SmartParking

Smart parking system prototype in C++ (2018). This repository holds Arduino sketches and HTML pages that explore distance and motion sensing, Firebase connectivity, and a simple slot-status web view.

The files are separate experiments. The ultrasonic sketch reports distances over serial. The Firebase sketch writes a software-toggled `object` value. The web page reads the `Slot1` field.

## What it does

### Motion indicator (`PIR.ino`)

A digital sensor on pin 13 is sampled once per second. When the reading is `HIGH`, an LED on pin 12 turns on and the sketch prints `Motion detected!`. When the reading is `LOW`, the LED turns off and the sketch prints `Motion absent!`.

### Ultrasonic distance monitor (`park2.ino`)

Two ultrasonic sensors measure distance. Each sensor has its own LED and buzzer. Distance is computed in centimeters as `duration * 0.034 / 2`.

- If the measured distance is 5 cm or less, the LED is turned on and the buzzer is turned off.
- If the measured distance is greater than 5 cm, the LED is turned off and the buzzer is turned on.

Both distances are printed to the serial monitor.

### Firebase occupancy demo (`parking_firebase_nodemcu.ino`)

This ESP8266 sketch connects to Wi-Fi, then to Firebase Realtime Database. After connecting, it writes the value `1` to the `object` field. In the main loop it writes the current occupancy flag to `object`, flips that flag between `0` and `1`, and waits five seconds. The occupancy flag is toggled in software.

The sketch is based on Google's `FirebaseRoom_ESP8266` sample. Unused sample code for Grove sensors and actuators remains in comments.

### Slot status page (`com web code.txt`)

An HTML page titled **Leanovate Parking Solution** loads the Firebase JavaScript SDK (3.6.9) and listens for Realtime Database updates. It shows a five-row table for Slot 1 through Slot 5.

- Slot 1 is colored from the database value `Slot1`: green when the value is `Vacant`, otherwise red.
- Slots 2 through 5 are hard-coded as `Filled` in the page script, so those rows stay red.

The page references background and logo images named `slot.jpg` and `index.jpg`.

### Welcome page (`smartweb.txt`)

A short HTML page with the heading **Smart Parking System**, an image (`a.jpg`), and the text **Welcome to the Smart Parking Lot**.

## Hardware and services

Hardware and services named or implied by the code:

| Item | Where it appears |
| --- | --- |
| Digital motion sensor and LED | `PIR.ino` (sensor on pin 13, LED on pin 12) |
| Two ultrasonic sensors, two LEDs, two buzzers | `park2.ino` (NodeMCU-style pins `D0`–`D7`) |
| ESP8266 board | `parking_firebase_nodemcu.ino` (`ESP8266WiFi.h`; filename refers to NodeMCU) |
| Wi-Fi network | `parking_firebase_nodemcu.ino` |
| Firebase Realtime Database | `parking_firebase_nodemcu.ino` and `com web code.txt` |
| Firebase Arduino library | `parking_firebase_nodemcu.ino` (`FirebaseArduino.h`) |
| Firebase JavaScript SDK 3.6.9 | `com web code.txt` |

`park2.ino` pin mapping:

| Role | Sensor 1 | Sensor 2 |
| --- | --- | --- |
| Ultrasonic trigger | `D1` | `D0` |
| Ultrasonic echo | `D2` | `D5` |
| Buzzer | `D3` | `D6` |
| LED | `D4` | `D7` |

## Repository files

| File | Purpose |
| --- | --- |
| `PIR.ino` | Reads a digital sensor and drives an LED and serial messages for motion present or absent. |
| `park2.ino` | Measures distance with two ultrasonic sensors and drives each sensor's LED and buzzer. |
| `parking_firebase_nodemcu.ino` | Connects an ESP8266 to Wi-Fi and Firebase, then writes a toggling `object` value. |
| `com web code.txt` | HTML/JavaScript page that displays five parking slots from Firebase (only Slot 1 is live). |
| `smartweb.txt` | Static welcome page for the parking lot. |
| `README.md` | This file. |

## Setup

Each `.ino` file is a separate sketch with its own `setup()` and `loop()`. Compile and upload one sketch at a time.

Credential setup for the NodeMCU sketch and the parking web page is documented in `KEYS.md`. Copy `.env.example` to a gitignored `.env`, fill in the placeholders, then run `python3 scripts/generate_keys.py`. That writes gitignored `secrets.h` for `parking_firebase_nodemcu.ino` and gitignored `firebase-config.js` for `com web code.txt`. Follow `KEYS.md` for the full steps, including where those generated files need to live after any sketch layout change. Do not commit real credentials.

### `PIR.ino`

1. Connect the digital sensor to pin 13 and the LED to pin 12.
2. Upload the sketch to a board that matches those pin numbers.
3. Watch the LED: it turns on when the sensor reads `HIGH` and turns off when the sensor reads `LOW`. The sketch calls `Serial.println()` with `Motion detected!` or `Motion absent!`, and it does not call `Serial.begin()`.

### `park2.ino`

1. Wire the two ultrasonic sensors, LEDs, and buzzers to the pins in the table above.
2. Upload the sketch.
3. Open the serial monitor at 9600 baud to read `Distance` and `Distancea`.

### `parking_firebase_nodemcu.ino`

1. Install ESP8266 board support and the `FirebaseArduino` library.
2. Create the local keys files as described in `KEYS.md` so the sketch can include the generated `secrets.h` (Wi-Fi SSID, Wi-Fi password, Firebase host, and Firebase auth token).
3. Upload the sketch to an ESP8266 board.
4. Open the serial monitor at 9600 baud. The sketch prints connection progress and the local IP address, then writes `object` in Firebase.

### Web pages

1. Open `smartweb.txt` in a browser to view the welcome page. Place `a.jpg` beside that page if you want the image to load.
2. Generate `firebase-config.js` as described in `KEYS.md`, then open `com web code.txt` in a browser so the page can load that config. Place `slot.jpg` and `index.jpg` beside the page if you want those images to load.
3. For Slot 1 to change color, the database must contain a `Slot1` field whose value is the string `Vacant` or another status string. The firmware sketch writes the `object` field as `0` or `1`.

## Notes

- `park2.ino` comments say the trigger pin is held high for 10 microseconds, but the code uses `delayMicroseconds(1000)`.
- `com web code.txt` has a malformed paragraph tag (`<p " align="center"`).
- The HTML files reference image files `a.jpg`, `slot.jpg`, and `index.jpg`.
- `parking_firebase_nodemcu.ino` retains the Apache 2.0 header from the Google sample it was adapted from.
