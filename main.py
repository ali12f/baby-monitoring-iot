# main.py
# BabyBreath main system loop
# Runs everything together every 2 seconds

import time
from modules.sensor_simulator import read_all_sensors, start_manual_listener
from modules.ai_monitor       import (update_movement_time, calculate_health_score,
                                      get_alert_level, get_level_name)
from modules.database         import save_reading, save_alert
from modules.mqtt_client      import connect, publish
from modules.actuators        import update_status, update_lcd_readings
from modules.alerts           import trigger_alert

# ── Startup ──────────────────────────────────────────────────────────────────
print("=" * 50)
print("   BabyBreath System Starting...")
print("=" * 50)

start_manual_listener()   # start listening for your commands
connect()                 # connect to MQTT broker
time.sleep(1)

last_alert_time  = 0
last_danger_time = 0
danger_sent      = False
last_alert_level = 0
reading_count    = 0

# ── Main Loop ─────────────────────────────────────────────────────────────────
while True:
    reading_count += 1
    print(f"\n{'='*50}")
    print(f"  Reading #{reading_count}  |  Time: {time.strftime('%H:%M:%S')}")
    print(f"{'='*50}")

    # 1. Read all sensor data
    data = read_all_sensors()
    print(f"  Temp: {data['temperature']}C  |  Humidity: {data['humidity']}%")
    print(f"  Air: {'Good' if data['air_quality']==0 else 'POOR'}  |  "
          f"Motion: {data['motion']}  |  Breathing: {data['vibration']}")

    # 2. Update movement clock if baby is moving or breathing
    if data["motion"] or data["vibration"]:
        update_movement_time()

    # 3. Calculate health score and alert level
    score = calculate_health_score(data)
    level = get_alert_level(score)
    data["health_score"]  = score
    data["alert_level"]   = level

    print(f"\n  Health Score: {score}/100  |  Status: {get_level_name(level)}")

    # 4. Update physical outputs (LED + buzzer)
    update_status(level, score)
    update_lcd_readings(data["temperature"], data["humidity"], score)

    # 5. Publish data via MQTT
    publish(data)

    # 6. Save to database
    save_reading(data)

    # 7. Send alert if level changed and enough time passed
    now = time.time()
    
    if level == 3 and not danger_sent:
        # DANGER — sends only ONCE until manually reset
        trigger_alert(level, score, data)
        save_alert(level, f"DANGER triggered. Score: {score}")
        last_danger_time = now
        danger_sent = True
    elif level >= 2 and level < 3 and (now - last_alert_time) > 120:
        # WARNING/WATCH — repeats every 120 seconds if condition persists
        trigger_alert(level, score, data)
        save_alert(level, f"Alert level {level} triggered. Score: {score}")
        last_alert_time = now

    # Reset danger flag when score recovers back to safe
    if level < 3:
        danger_sent = False

    last_alert_level = level
    time.sleep(2)   # wait 2 seconds before next reading