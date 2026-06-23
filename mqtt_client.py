# mqtt_client.py
# Handles MQTT communication
# For now connects to local Mosquitto broker on your laptop

import paho.mqtt.client as mqtt
import json

BROKER   = "localhost"   # your laptop is the broker for now
TOPIC_PUB = "babybreath/data"
TOPIC_SUB = "babybreath/command"

client = mqtt.Client()

def on_connect(c, userdata, flags, rc):
    if rc == 0:
        print("  [MQTT] Connected to broker successfully")
        c.subscribe(TOPIC_SUB)
    else:
        print(f"  [MQTT] Connection failed with code {rc}")

def on_message(c, userdata, msg):
    print(f"  [MQTT] Command received: {msg.payload.decode()}")

client.on_connect = on_connect
client.on_message = on_message

def connect():
    try:
        client.connect(BROKER, 1883, 60)
        client.loop_start()
    except Exception as e:
        print(f"  [MQTT] Could not connect: {e}")

def publish(data_dict):
    try:
        payload = json.dumps(data_dict)
        client.publish(TOPIC_PUB, payload)
    except Exception as e:
        print(f"  [MQTT] Publish error: {e}")