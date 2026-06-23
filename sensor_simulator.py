# sensor_simulator.py
# Simulates all BabyBreath sensors without Raspberry Pi
# Auto: temperature, humidity, air_quality
# Manual: motion and vibration (you type in terminal)

import random
import threading
import time as _time

# These will be controlled manually by typing in terminal
manual_motion    = False
manual_vibration = True   # starts as True (baby breathing normally)
baby_alive       = True   # when True, auto-pulses vibration every 3s

def listen_for_manual_input():
    """Runs in background - lets you type commands in terminal"""
    global manual_motion, manual_vibration, baby_alive
    print("\n--- SENSOR CONTROL ---")
    print("Type 'motion on'     to simulate baby moving")
    print("Type 'motion off'    to simulate baby still")
    print("Type 'breath on'     to simulate baby breathing")
    print("Type 'breath off'    to simulate NO breathing (DANGER)")
    print("Type 'danger'        to simulate full emergency")
    print("Type 'safe'          to reset everything to safe")
    print("----------------------\n")

    while True:
        command = input("").strip().lower()
        if command == "motion on":
            manual_motion = True
            print(">> Motion: ON")
        elif command == "motion off":
            manual_motion = False
            print(">> Motion: OFF")
        elif command == "breath on":
            manual_vibration = True
            baby_alive       = True
            print(">> Breathing: ON (normal)")
        elif command == "breath off":
            manual_vibration = False
            baby_alive       = False
            print(">> Breathing: OFF (DANGER!)")
        elif command == "danger":
            manual_motion    = False
            manual_vibration = False
            baby_alive       = False
            print(">> DANGER MODE - no motion, no breathing!")
        elif command == "safe":
            manual_motion    = True
            manual_vibration = True
            baby_alive       = True
            print(">> SAFE MODE - everything normal")
        else:
            print(">> Unknown command. Try: motion on/off, breath on/off, danger, safe")

def start_manual_listener():
    """Start the manual input listener in background thread"""
    thread = threading.Thread(target=listen_for_manual_input, daemon=True)
    thread.start()

def read_temperature():
    """Auto simulated - varies slightly like a real room"""
    base = 21.0
    return round(base + random.uniform(-1.5, 1.5), 1)

def read_humidity():
    """Auto simulated - varies like real humidity"""
    base = 50.0
    return round(base + random.uniform(-5.0, 5.0), 1)

def read_air_quality():
    """Auto simulated - 0=good air, 1=bad air"""
    # 90% chance good air, 10% chance bad air automatically
    return 0 if random.random() > 0.1 else 1

def read_motion():
    """Manual controlled"""
    return manual_motion

def read_vibration():
    """
    If baby_alive is True, always returns True (auto breathing).
    Only returns False if manually set to breath off or danger mode.
    """
    if baby_alive:
        return True
    return manual_vibration

def read_all_sensors():
    """Returns all sensor readings as a dictionary"""
    return {
        "temperature":  read_temperature(),
        "humidity":     read_humidity(),
        "air_quality":  read_air_quality(),
        "motion":       read_motion(),
        "vibration":    read_vibration()
    }