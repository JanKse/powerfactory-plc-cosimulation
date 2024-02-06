from pf_sim2 import PF_Sim


import mosaik_api_v3
import mosaik.exceptions
import logging

logger = logging.getLogger('powerfactory.mosaik')

class PowerFactoryRMSSimulator(PF_Sim):
    def __init__(self):
        super().__init__()



def main():
    mosaik_api_v3.start_simulation(PowerFactoryRMSSimulator())