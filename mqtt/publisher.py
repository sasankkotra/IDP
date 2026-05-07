"""Simple MQTT publisher using paho-mqtt to publish JSON payloads."""
import json
import time
import paho.mqtt.client as mqtt


class MQTTPublisher:
    def __init__(self, broker="localhost", port=1883, client_id="publisher"):
        self.client = mqtt.Client(client_id)
        self.client.connect(broker, port)

    def publish(self, topic, payload, qos=0):
        if not isinstance(payload, str):
            payload = json.dumps(payload)
        self.client.publish(topic, payload, qos=qos)

    def loop(self, duration=0.1):
        # optional helper to let client process network events
        self.client.loop(duration)
