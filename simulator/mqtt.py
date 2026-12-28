import os, paho.mqtt.client as mqtt
from dotenv import load_dotenv
load_dotenv()

def client():
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    if os.getenv("MQTT_USER"): c.username_pw_set(os.getenv("MQTT_USER"), os.getenv("MQTT_PASSWORD"))
    if os.getenv("MQTT_TLS", "1") == "1": c.tls_set()
    return c

def connect(c):
    c.connect(os.environ["MQTT_HOST"], int(os.getenv("MQTT_PORT", "8883")))
