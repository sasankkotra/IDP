"""Simple MQTT subscriber for topics of interest."""
import paho.mqtt.client as mqtt
import json


def on_connect(client, userdata, flags, rc):
    print("Connected with result code", rc)
    client.subscribe([("hydrogen/solar", 0), ("hydrogen/storage", 0), ("hydrogen/fuelcell", 0)])


def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode()
        data = json.loads(payload)
    except Exception:
        data = msg.payload.decode()
    print(msg.topic, data)


def run_subscriber(broker="localhost", port=1883):
    client = mqtt.Client("subscriber")
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(broker, port)
    client.loop_forever()

if __name__ == "__main__":
    run_subscriber()
