import time
from time import sleep

from mqtt_interface import MqttInterface

TILT_INDEX = 0
PAN_INDEX = 1-TILT_INDEX



if __name__ == "__main__":

    curr_angle = [-20.0, 0.0]
    curr_index = PAN_INDEX

    # indicates that latest angles has been received or not
    # using list because bool varialble is immutable so cannot be modified by update_angles fun
    updated = [False]


    def update_angles(tilt, pan):
        curr_angle[TILT_INDEX] = tilt
        curr_angle[PAN_INDEX] = pan
        for i in range(2):
            curr_angle[i] = round(curr_angle[i], 0)

        updated[0] = True
        print(f'pan: {curr_angle[PAN_INDEX]} tilt: {curr_angle[TILT_INDEX]} updated: {updated[0]}')


    mqttInterface = MqttInterface(update_angles)
    mqttInterface.start()


    query_sent = False
    tilt_angles = [-0, -90]
    pan_angles = [120, -120]
    index = 0

    while True:
        if mqttInterface.client is None:
            print('waiting for mqtt ...')
            sleep(1)
        else:
            break

    mqttInterface.send_query()
    target_set = False
    target_reached = False
    while True:

        try:

            print(f'is updated: {updated[0]}')
            if updated[0]:
                if target_set:
                    target_reached = True
                    for i in range(2):
                        angles = tilt_angles if i == TILT_INDEX else pan_angles
                        if abs(curr_angle[i]-angles[1-index]) > 0.5:
                            print(f'error: id: {i+1} -> target: {angles[1-index]} found {curr_angle[i]} !!!')
                            target_reached = False

                    sleep(0.5)

                if target_reached or not target_set:
                    alpha = tilt_angles[index]
                    beta = pan_angles[index]
                    updated[0] = False
                    mqttInterface.send_tilt_angle(alpha)
                    sleep(0.5)
                    mqttInterface.send_pan_angle(beta)
                    sleep(0.5)
                    target_set = True

                    index = 1-index

                else:
                    time.sleep(0.5)
                    print('waiting for target to be reached')


            else:
                time.sleep(1)
                print('sleeping...')



        except KeyboardInterrupt:
            print(f'Exiting !!!')
            break

    mqttInterface.disconnect()

