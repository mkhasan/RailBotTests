
from motion_maker import MotionMaker
from mqtt_interface import MqttInterface
import params

import logging
import sys
import time

if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format='%(levelname)s: %(message)s')
    search = None
    if len(sys.argv) > 1:
        if sys.argv[1] == "back" or sys.argv[1] == "-1"  or sys.argv[1] == "b":
            search = "back"
        else:
            search = "front"



    mqttInterface = MqttInterface()
    mqttInterface.start()

    while mqttInterface.connected == False:
        logging.debug(f'waiting to be connected')
        time.sleep(1)

    motionMaker = MotionMaker(mqttInterface)
    mqttInterface.on_update = motionMaker.update_info

    if search is not None:
        logging.debug(f'going {search}')
        mqttInterface.target_velocity((1 if search == "front" else -1 ) * 2.0)
        motionMaker.info['init'] = False


    while True:
        ch = input("Enter input: ")


        try:
            val = float(ch)
            if motionMaker.info['location'] is None:
                logging.error(f'waiting for homing ...')
                continue


            if abs(val) >= 0 and abs(val) < 10.0:
                mqttInterface.target_velocity(val)
            else:
                mqttInterface.abs_dist(val, 4)

        except ValueError:
            if ch == 't':
                motionMaker.active = False
                mqttInterface.target_velocity(0)

            elif ch == 'l':
                logging.info(f'location: {motionMaker.info["location"]}')

            elif ch == 'x':
                motionMaker.active = False
                mqttInterface.target_velocity(-100)
                break

            elif ch == 'q':
                motionMaker.active = False
                break



    time.sleep(0.5)
    mqttInterface.disconnect()
