import subprocess
import csv
import os
import time
from datetime import datetime
from gpiozero import Buzzer
import requests

# =====================================================
# TELEGRAM SETTINGS
# =====================================================

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

telegram_sent = False

# =====================================================
# TEAM NAYARA DRONE DETECTION SYSTEM
# =====================================================

LOG_FILE = "team_nayara_log.csv"

BUZZER_PIN = 18
buzzer = Buzzer(BUZZER_PIN)

DRONE_PATTERNS = [
    "PLUTO",
    "PLUTOX",
    "TELLO",
    "DJI",
    "MAVIC",
    "PHANTOM",
    "MINI",
    "AIR3",
    "DRONE",
    "UAV"
]

THRESHOLD = -18

# =====================================================
# TELEGRAM ALERT
# =====================================================

def send_telegram_alert(message):

    global telegram_sent

    if telegram_sent:
        return

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    try:

        response = requests.post(
            url,
            data={
                "chat_id": CHAT_ID,
                "text": message
            },
            timeout=5
        )

        if response.status_code == 200:
            print("Telegram Alert Sent")
            telegram_sent = True
        else:
            print("Telegram Error:", response.text)

    except Exception as e:

        print("Telegram Error:", e)

# =====================================================
# BUZZER
# =====================================================

def buzzer_alert():

    print("BUZZER ALERT!")

    for _ in range(5):

        buzzer.on()
        time.sleep(0.25)

        buzzer.off()
        time.sleep(0.15)

# =====================================================
# LOGGING
# =====================================================

def log_event(source, name, value):

    file_exists = os.path.exists(LOG_FILE)

    with open(LOG_FILE, "a", newline="") as f:

        writer = csv.writer(f)

        if not file_exists:

            writer.writerow([
                "timestamp",
                "source",
                "name",
                "value"
            ])

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            source,
            name,
            value
        ])

# =====================================================
# MAIN
# =====================================================

print("=" * 60)
print("TEAM NAYARA DRONE DETECTION SYSTEM")
print("=" * 60)

# -----------------------------------------------------
# STEP 1 : RF SCAN
# -----------------------------------------------------

print("\n[1] RF Scan Starting...")

try:

    subprocess.run([
        "rtl_power",
        "-f", "433M:435M:10k",
        "-g", "30",
        "-i", "1",
        "-e", "10",
        "scan433.csv"
    ])

    print("[OK] RF Scan Complete")

except Exception as e:

    print("RTL-SDR Error:", e)

# -----------------------------------------------------
# STEP 2 : RF ANALYSIS
# -----------------------------------------------------

print("\n[2] RF Analysis")

rf_detected = False
last_freq = None
last_power = None

if os.path.exists("scan433.csv"):

    with open("scan433.csv") as f:

        line = f.readline()

        if line:

            cols = line.split(",")

            start_freq = float(cols[2])
            step = float(cols[4])

            powers = cols[6:]

            for i, value in enumerate(powers):

                try:
                    power = float(value)
                except:
                    continue

                if power > THRESHOLD:

                    freq = round(
                        (start_freq + i * step) / 1000000,
                        3
                    )

                    print(
                        f"[RF ALERT] {freq} MHz Power={power}"
                    )

                    log_event(
                        "RF",
                        f"{freq} MHz",
                        power
                    )

                    last_freq = freq
                    last_power = power

                    rf_detected = True

    if rf_detected:

        print("\nRF ACTIVITY DETECTED!")
        buzzer_alert()

        send_telegram_alert(
            f"""ðŸš¨ TEAM NAYARA RF ALERT ðŸš¨

Frequency: {last_freq} MHz
Power: {last_power} dB

Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        )

    else:

        print("No significant RF peaks.")

else:

    print("scan433.csv not found")

# -----------------------------------------------------
# STEP 3 : WIFI DRONE DETECTION
# -----------------------------------------------------

print("\n[3] Drone Wi-Fi Detection")

try:

    result = subprocess.run(
        [
            "nmcli",
            "-t",
            "-f",
            "SSID,SIGNAL",
            "dev",
            "wifi"
        ],
        capture_output=True,
        text=True
    )

    drone_found = False

    for line in result.stdout.splitlines():

        if not line.strip():
            continue

        parts = line.split(":")

        if len(parts) < 2:
            continue

        ssid = parts[0]
        signal = parts[1]

        if any(
            pattern in ssid.upper()
            for pattern in DRONE_PATTERNS
        ):

            print("\nðŸš DRONE DETECTED")
            print("SSID   :", ssid)
            print("Signal :", signal)

            log_event(
                "WIFI",
                ssid,
                signal
            )

            drone_found = True

            buzzer_alert()

            telegram_sent = False

            send_telegram_alert(
                f"""ðŸš TEAM NAYARA DRONE DETECTED

SSID: {ssid}
Signal: {signal}

Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
            )

    if not drone_found:

        print("No known drones detected.")

except Exception as e:

    print("Wi-Fi Error:", e)

# -----------------------------------------------------
# FINISH
# -----------------------------------------------------

print("\nFinished.")
print("Log File :", LOG_FILE)

telegram_sent = False

try:
    buzzer.off()
except:
    pass
