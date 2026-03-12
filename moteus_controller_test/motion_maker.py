
import time
import logging
from operator import index

from mqtt_interface import MqttInterface

class MotionMaker():
    def __init__(self, mqttInterface):
        self.mqttInterface = mqttInterface
        self.init = False
        self.location = None
        self.info = {'dir': 1, 'target_reached': False, 'location': None, 'init': True}
        self.count = -1
        self.STEP = 10
        self.values = [5000, -300]
        self.index = 0
        self.active = True
        self.DIST_VELO = 6

    def update_info(self, dir, target_reached, location):
        self.info['dir'] = dir
        self.info['location'] = location
        self.info['target_reached'] = target_reached

        if self.active:
            if self.info['init'] == False:
                logging.debug(f'checking ...')
                if location is not None and abs(location) >= 300:
                    self.mqttInterface.target_velocity(0)
                    self.info['init'] = True
            else:
                self.count = (self.count + 1) % self.STEP
                if self.count == 0:
                    self.mqttInterface.abs_dist(self.values[self.index], self.DIST_VELO)
                    logging.debug(f'cmd: abs_dist: {self.values[self.index]} given')
                    self.index = (self.index + 1) % (len(self.values))
                if self.info['target_reached'] == False:
                    self.count = 1
                logging.info(f'count: {self.count}')





if __name__ == "__main__":
    # usage
    pass