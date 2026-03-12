from mqtt_interface import MqttInterface

TILT_INDEX = 0
PAN_INDEX = 1-TILT_INDEX



if __name__ == "__main__":

    curr_angle = [-20.0, 0.0]
    curr_index = TILT_INDEX
    STEP = 5.0

    # indicates that latest angles has been received or not
    # using list because bool varialble is immutable so cannot be modified by update_angles fun
    updated = [False]


    def update_angles(tilt, pan):
        curr_angle[TILT_INDEX] = tilt
        curr_angle[PAN_INDEX] = pan
        for i in range(2):
            curr_angle[i] = round(curr_angle[i], 0)
        print(f'pan: {curr_angle[PAN_INDEX]} tilt: {curr_angle[TILT_INDEX]}')
        updated[0] = True

    mqttInterface = MqttInterface(update_angles)
    mqttInterface.start()

    print(f'{"PAN" if curr_index == PAN_INDEX else "TILT"} selected')

    while True:
        ch = input("Enter input: ")


        try:
            val = float(ch)
            print(f'{"pan" if curr_index == PAN_INDEX else "tilt"}: {val} degs')
            #if updated[0] == True:
            updated[0] = False
            if curr_index == TILT_INDEX:
                mqttInterface.send_tilt_angle(val)
            else:
                mqttInterface.send_pan_angle(val)
            #else:
            #    print(f'not updated (error in last cmd ???)')
            #    continue

        except ValueError:

            if ch == 'x':
                print('exiting ...')
                break

            elif ch == '?':
                mqttInterface.send_query()

            elif ch == "p":
                curr_index = PAN_INDEX
                print(f'PAN selected')

            elif ch == "t":
                curr_index = TILT_INDEX
                print(f'TILT selected')

            else:       # all the commands that requires updated values of angles

                if updated[0] == True:

                    updated[0] = False # expecting that one of next 4 cmd will be executed...in that case update will be requierd
                    if ch == 'd':
                       temp = curr_angle[TILT_INDEX] - STEP
                       mqttInterface.send_tilt_angle(temp)

                    elif ch == 'u':
                        temp = curr_angle[TILT_INDEX] = STEP
                        mqttInterface.send_tilt_angle(temp)

                    elif ch == 'l':
                        temp = curr_angle[PAN_INDEX] - STEP
                        mqttInterface.send_pan_angle(temp)

                    elif ch == 'r':
                        temp = curr_angle[PAN_INDEX] + STEP
                        mqttInterface.send_pan_angle(temp)

                    else:
                        updated[0] = True

                else:
                    print(f'not updated (error in last cmd ???)')
                    continue

    mqttInterface.disconnect()

