import threading
import params
import logging
import random
import time
from paho.mqtt import client as mqtt_client

class MqttInterface(threading.Thread):
    def __init__(self, on_update = None):
        self.sub_topics = [params.TOPIC_RBOOT_STATUS_SUB,]

        self.client_id = f'subscribe-{random.randint(0, 100)}'

        self.client = None

        self.on_update = on_update

        threading.Thread.__init__(self)
        print(f'in mqtt-interface')
        self.daemon = False
        self.quit = False
        self.connected = False

    def run(self):

        waiting_time = 3

        self.connected = False
        while self.connected == False:
            try:
                self.client = self.connect_mqtt()
                self.connected = True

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

        client.connect(params.MQTT_BROKER, params.MQTT_PORT)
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
                if msg.topic == params.TOPIC_RBOOT_STATUS_SUB:
                    payload = msg.payload.decode('utf-8')
                    #logging.debug(f'msg payload: {payload}')
                    parts = payload.split()
                    if len(parts) == 4:
                        dir = int(parts[0])
                        temp = int(parts[1])
                        target_reached = bool(temp)
                        location = None if parts[-1] == "None" else float(parts[-1])

                        if self.on_update is not None:
                            self.on_update(dir, target_reached, location)
                            logging.debug(f'target reached: {target_reached}')


            except ValueError as err:
                logging.critical(f'value error: {err} occured ')
            except Exception as error:
                logging.critical("An exception occurred:", error)

        for sub_topic in self.sub_topics:
            self.client.subscribe(sub_topic)

        self.client.on_message = on_message

    def target_velocity(self, velocity):
        assert abs(velocity) <= 10 or velocity == -100
        msg = f'{velocity}'
        self.client.publish(params.TOPIC_TARGET_VELOCITY_PUB, msg)

    def abs_dist(self, location, velocity):
        assert velocity > 0
        msg = f'{location} {velocity}'
        self.client.publish(params.TOPIC_ABS_DIST_PUB, msg)

    def relative_dist(self, location, velocity):
        assert velocity > 0
        msg = f'{location} {velocity}'
        self.client.publish(params.TOPIC_RELATIVE_DIST_PUB, msg)



    def disconnect(self):
        self.client.disconnect()
        self.quit = True
