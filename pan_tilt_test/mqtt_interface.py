import threading
import params
import logging
import random
import time
from paho.mqtt import client as mqtt_client

class MqttInterface(threading.Thread):
    def __init__(self, on_update):
        self.sub_topics = [params.DYNAMIXEL_INFO_SUB,]

        self.client_id = f'subscribe-{random.randint(0, 100)}'

        self.client = None

        self.on_update = on_update

        threading.Thread.__init__(self)
        print(f'in mqtt-interface')
        self.daemon = False
        self.quit = False

    def run(self):

        waiting_time = 3

        connected = False
        while connected == False:
            try:
                self.client = self.connect_mqtt()
                connected = True

            except Exception as error:
                print(f'mqtt connection error: {error}')
                print(f"waiting for {waiting_time} sec", flush=True)
                time.sleep(waiting_time)

        print("going for loop", flush=True)
        self.subscribe(self.client)
        self.client.loop_forever()

    def connect_mqtt(self) -> mqtt_client:
        def on_connect(client, userdata, flags, rc):
            if rc == 0:
                print("Connected to MQTT Broker!")
                # self.robotStatus.set_client(self.client)


            else:
                print("Failed to connect, return code %d\n", rc)

        client = mqtt_client.Client()

        # client.username_pw_set(username, password)
        client.on_connect = on_connect

        client.connect(params.BROKER, params.MQTT_PORT)
        print("connected")
        # should be true upon receiving request...for the time being using it for test
        self.publish_location = True
        return client

    def on_disconnect(self, client, userdata, rc):
        print("Disconnected with rc =", rc)
        # rc != 0 means unexpected disconnect
        if rc != 0:
            print("Unexpected disconnect. Attempting reconnect...")
            self.reconnect(client)

    def reconnect(self, client):
        while True:
            try:
                client.reconnect()
                print("Reconnected!")
                break
            except Exception as e:
                print("Reconnect failed:", e)
                time.sleep(2)

    def subscribe(self, client: mqtt_client):
        def on_message(client, userdata, msg):

            try:
                if msg.topic == params.DYNAMIXEL_INFO_SUB:
                    payload = msg.payload.decode('utf-8')
                    print(f'msg payload: {payload}')
                    parts = payload.split()
                    if len(parts) == 2:
                        pan_angle = float(parts[0])
                        tilt_angle = float(parts[1])
                        self.on_update(tilt_angle, pan_angle)




            except ValueError as err:
                logging.critical(f'value error: {err} occured ')
            except Exception as error:
                logging.critical("An exception occurred:", error)

        for sub_topic in self.sub_topics:
            self.client.subscribe(sub_topic)

        self.client.on_message = on_message

    def send_pan_angle(self, theta):
        msg = f'{theta}'
        self.client.publish(params.DYNAMIXEL_TARGET_PAN, msg)

    def send_tilt_angle(self, theta):
        msg = f'{theta}'
        self.client.publish(params.DYNAMIXEL_TARGET_TILT, msg)

    def send_query(self):
        self.client.publish(params.DYNAMIXEL_QUERY, "")


    def disconnect(self):
        self.client.disconnect()
        self.quit = True
