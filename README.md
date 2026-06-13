# Team Nayara - Drone Detection System

A lightweight, automated Python-based drone detection system designed for Raspberry Pi. It combines **Radio Frequency (RF) analysis** and **Wi-Fi SSID scanning** to identify nearby drones and trigger real-time alerts.

---

## 🚀 Features

*   **Dual-Vector Detection**:
    *   **RF Signal Scanning**: Leverages RTL-SDR (`rtl_power`) to monitor the 433 MHz band, capturing signal peaks above a configurable threshold.
    *   **Wi-Fi Probe Scanning**: Queries local Wi-Fi networks using `nmcli` to identify active drone SSIDs matching common manufacturer signatures.
*   **Instant Alerts**:
    *   **Buzzer Alert**: Triggers a local physical buzzer using the Raspberry Pi's GPIO pins (`gpiozero`).
    *   **Telegram Notifications**: Delivers immediate telemetry details (SSID, Signal Strength, RF Frequency, and Power levels) directly to your Telegram chat.
*   **Structured Logging**: Automatically logs events with timestamps, source types, names, and values to a CSV file (`team_nayara_log.csv`) for post-mission analysis.

---

## 🛠️ Hardware Requirements

*   **Raspberry Pi** (or similar Linux SBC)
*   **RTL-SDR USB Dongle** (with antenna tuned for 433 MHz)
*   **Active Buzzer** connected to **GPIO Pin 18**

---

## 📦 Software Prerequisites

Before running the detector, ensure you have the required OS utilities and Python libraries installed.

### 1. System Dependencies
Ensure `rtl-sdr` and `NetworkManager` are installed on your system:
```bash
sudo apt-get update
sudo apt-get install rtl-sdr network-manager
```

### 2. Python Packages
Install the required Python packages:
```bash
pip install requests gpiozero rpi.gpio
```

---

## ⚙️ Configuration

Open [drone_detection.py](drone_detection.py) to configure the settings:

*   **Telegram Bot Credentials**:
    ```python
    BOT_TOKEN = "your-telegram-bot-token"
    CHAT_ID = "your-telegram-chat-id"
    ```
*   **Buzzer Connection**:
    ```python
    BUZZER_PIN = 18  # GPIO Pin number
    ```
*   **Detection Parameters**:
    ```python
    THRESHOLD = -18  # RF power threshold (dB)
    DRONE_PATTERNS = ["PLUTO", "PLUTOX", "TELLO", "DJI", "MAVIC", "PHANTOM", "MINI", "AIR3", "DRONE", "UAV"]
    ```

---

## 🏃 Execution

Simply execute the script using Python:
```bash
python drone_detection.py
```

---

## 📊 Output Logs

All detection events are recorded in `team_nayara_log.csv` in the following format:
| timestamp | source | name | value |
| :--- | :--- | :--- | :--- |
| `2026-06-13 22:00:00` | `RF` | `433.5 MHz` | `-12.5` |
| `2026-06-13 22:01:15` | `WIFI` | `TELLO-C83B92` | `78` |
