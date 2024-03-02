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

 

    testing_project = ['mosaik_example', 'Nine Bus System OPC', 'DP_PFC']
    
 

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
    
    pfsim = world.start('RMS_Sim', project_name='DP_PFC', options={'study_case':'LFS\Without compensation', 'step_size': 5, 'sim_step_size': 0.01})
    opcua_collector = world.start('OPC_UA_Collector', options={'step_size': 5, 'url': 'opc.tcp://192.168.1.10:4840'})
    # collector = world.start('Collector', step_size=10)
    
    Net = pfsim.ElmNet(loc_name='Grid')
    Pmeas = Net.children_of_model('StaExtpmea')
    Qmeas = Net.children_of_model('StaExtqmea')
    Vmeas = Net.children_of_model('StaExtvmea') 
    Imeas = Net.children_of_model('StaExtimea')    
    StaSwitches = Net.children_of_model('StaSwitch')

    StaSwitches_clean = [e for e in StaSwitches if 'Ext_' in e.eid.split('\\')[1] and not e.eid.split('\\')[3].startswith('Switch')]
    
    # get init values
    switch_init_pos = world.get_data(StaSwitches_clean, 'e:isclosed')
    
    # monitor = collector.Monitor()
    opc_ua_client = opcua_collector.OPC_UA_Collector()
    # world.connect(Last1,opc_ua_client,"s:Pext")
    mosaik.util.connect_many_to_one(world,Pmeas, opc_ua_client, 'e:Pcal')
    mosaik.util.connect_many_to_one(world,Qmeas, opc_ua_client, 'e:Qcal')
    mosaik.util.connect_many_to_one(world,Vmeas, opc_ua_client, 'e:Ucal')
    mosaik.util.connect_many_to_one(world,Imeas, opc_ua_client, 'e:IMagncal')

    for StaSwitch in StaSwitches_clean:
        
        
        world.connect(StaSwitch, opc_ua_client, 'e:isclosed')
        val_out = ''
        terminal = StaSwitch.eid.split('\\')[1]
        if terminal.startswith('Ext_Term'):
            val_out = terminal.lstrip('Ext_') + '.'
        val_out = val_out + StaSwitch.eid.split('\\')[3].split('.')[0] + '.onOff'
        
        world.connect(opc_ua_client, StaSwitch, (val_out,'e:on_off'), time_shifted=True, initial_data={val_out: switch_init_pos[StaSwitch]['e:isclosed']})



    # mosaik.util.connect_many_to_one(world,StaSwitches_clean, opc_ua_client, 'e:isclosed', async_requests=True)
    # # mosaik.util.connect_many_to_one(world,opc_ua_client, StaSwitches_clean, 'e:isclosed', async_requests=True)
    world.run(until=END)
    

  