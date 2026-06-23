# ai_monitor.py
# Calculates baby health score and detects anomalies

import time

# Safe ranges for baby environment
SAFE_TEMP_MIN = 18.0
SAFE_TEMP_MAX = 22.0
SAFE_HUM_MIN  = 40.0
SAFE_HUM_MAX  = 60.0
NO_BREATH_LIMIT = 60   # seconds without breathing = danger

# Tracks last time movement was detected
last_movement_time = time.time()

def update_movement_time():
    """Call this every time baby moves or breathes"""
    global last_movement_time
    last_movement_time = time.time()

def seconds_without_movement():
    """Returns how many seconds since last movement"""
    return round(time.time() - last_movement_time, 1)

def calculate_health_score(data):
    """
    Calculates a score from 0 to 100.
    100 = perfectly safe
    0   = maximum danger
    """
    score = 100

    # Check temperature
    temp = data["temperature"]
    if temp < SAFE_TEMP_MIN or temp > SAFE_TEMP_MAX:
        score -= 25
        print(f"  [AI] Temperature out of range: {temp}C  (-25 points)")

    # Check humidity
    hum = data["humidity"]
    if hum < SAFE_HUM_MIN or hum > SAFE_HUM_MAX:
        score -= 20
        print(f"  [AI] Humidity out of range: {hum}%  (-20 points)")

    # Check air quality
    if data["air_quality"] == 1:
        score -= 20
        print("  [AI] Poor air quality detected  (-20 points)")

    # Check breathing/movement
    still_seconds = seconds_without_movement()
    if still_seconds > NO_BREATH_LIMIT:
        score -= 40
        print(f"  [AI] No movement for {still_seconds}s  (-40 points)")

    return max(0, score)   # score cannot go below 0

def get_alert_level(score):
    """
    Converts score to alert level:
    Level 0 = Safe     (score 80-100)
    Level 1 = Watch    (score 60-79)
    Level 2 = Warning  (score 40-59)  -> email sent
    Level 3 = Danger   (score 0-39)   -> SMS + email
    """
    if score >= 80:   return 0
    elif score >= 60: return 1
    elif score >= 40: return 2
    else:             return 3

def get_level_name(level):
    names = {0: "SAFE", 1: "WATCH", 2: "WARNING", 3: "DANGER"}
    return names.get(level, "UNKNOWN")