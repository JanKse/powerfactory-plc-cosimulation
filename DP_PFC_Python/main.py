# Imports
import sys
import os
import mosaik
# import mosaik_pf
from mosaik_pf import mosaik_tools, powerfactory_tools
import mosaik.util
POWERFACTORY_PATH = r"C:\\Program Files\\DIgSILENT\\PowerFactory 2023 SP5"
os.environ["PATH"] = POWERFACTORY_PATH + ";" + os.environ["PATH"]
sys.path.append(POWERFACTORY_PATH + "\\Python\\3.11")

import powerfactory as pf

# import asyncio
# from asyncua import Client


if __name__ == "__main__":

 

    testing_project = ['mosaik_example', 'Nine Bus System OPC']

 

    SIM_CONFIG = {
        'RMS_Sim': {
            'cmd': '%(python)s mosaik_pf//rms_sim.py %(addr)s',
        },
         'OPC_UA_Collector': {
            'cmd': '%(python)s mosaik_pf//opc_ua_collector.py %(addr)s',
        },
        'Collector': {
        'cmd': '%(python)s mosaik_pf//collector.py %(addr)s',
        }
    }

    END = 900  # 1 day
    # Create World, increase timeout for power-factory
    world = mosaik.World(SIM_CONFIG, {'start_timeout':60})
    
    pfsim = world.start('RMS_Sim', project_name=testing_project[1], options={'step_size': 10, 'sim_step_size': 0.01})
    opcua_collector = world.start('OPC_UA_Collector', options={'step_size': 10, 'url': 'opc.tcp://192.168.1.10:4840'})
    # collector = world.start('Collector', step_size=10)
    Net = pfsim.ElmNet(loc_name='Nine_Bus')
    # terminals = Netz.children_of_model('ElmTerm')
    loads = Net.children_of_model('ElmLod')
    Last1 = loads[0]
    # monitor = collector.Monitor()
    opc_ua_client = opcua_collector.OPC_UA_Collector()
    world.connect(Last1,opc_ua_client,"s:Pext")
    # mosaik.util.connect_many_to_one(world,terminals, monitor, 'm:Ul')
    world.run(until=END)
    

