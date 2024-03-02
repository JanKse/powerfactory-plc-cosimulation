"""
A simple data collector that prints all data when the simulation finishes.

"""
import collections
import pprint
from ctypes import c_int16
import mosaik_api_v3
from asyncua.sync import Client
from asyncua import ua
from mosaik_api_v3.types import OutputData, OutputRequest
META = {
    'type': 'event-based',
    'models': {
        'OPC_UA_Collector': {
            'public': True,
            'any_inputs': True,
            'params': [],
            'attrs': ['TerminalA.ExtSwitch.onOff', 'TerminalB.ExtSwitch.onOff', 'TerminalC.ExtSwitch.onOff', 'TerminalA_Compensation[1].onOff',
                      'TerminalB_Compensation[1].onOff','TerminalB_Compensation[2].onOff','TerminalB_Compensation[3].onOff',
                      'TerminalB_Compensation[4].onOff','TerminalB_Compensation[5].onOff','TerminalB_Compensation[6].onOff',
                      'TerminalB_Compensation[7].onOff','TerminalC_Compensation[1].onOff','TerminalC_Compensation[2].onOff',
                      'TerminalC_Compensation[3].onOff','TerminalC_Compensation[4].onOff','TerminalC_Compensation[5].onOff',
                      'TerminalC_Compensation[6].onOff'],
            'non-persistent': ['TerminalA.ExtSwitch.onOff', 'TerminalB.ExtSwitch.onOff', 'TerminalC.ExtSwitch.onOff', 'TerminalA_Compensation[1].onOff',
                               'TerminalB_Compensation[1].onOff','TerminalA_Compensation[1].onOff',
                      'TerminalB_Compensation[1].onOff','TerminalB_Compensation[2].onOff','TerminalB_Compensation[3].onOff',
                      'TerminalB_Compensation[4].onOff','TerminalB_Compensation[5].onOff','TerminalB_Compensation[6].onOff',
                      'TerminalB_Compensation[7].onOff','TerminalC_Compensation[1].onOff','TerminalC_Compensation[2].onOff',
                      'TerminalC_Compensation[3].onOff','TerminalC_Compensation[4].onOff','TerminalC_Compensation[5].onOff',
                      'TerminalC_Compensation[6].onOff'],
        },
        'StaSwitch': {
            'public': True,
            'params': [],
            'attrs': ['e:isclosed','e:on_off'],
            'non-persistent': ['e:on_off'],
        },
    },
}


class OPC_UA_Collector(mosaik_api_v3.Simulator):
    def __init__(self):
        super().__init__(META)
        self.eid = None
        self.step_size = None
        self.connected = None
        self.url = None
        self.client = None
        self.opcua_paths = []
        self.opc_pfsim_path = 'ns=4;s=|var|DP_PFC_AC500.Application.PFSim.'

    def init(self, sid, options, time_resolution):

        if options is not None:
            for attr, value in options.items():
                if value is not None:

                    if isinstance(getattr(self, attr),dict):
                        oldvalue = getattr(self,attr)
                        oldvalue.update(value)
                        value = oldvalue
                    setattr(self, attr,value)


        self.client = Client(self.url)
        self.client.connect()

        # self.step_size = step_size
        return self.meta

    def create(self, num, model):
        if num > 1 or self.eid is not None:
            raise RuntimeError('Can only create one instance of OPC UA interface.')

        self.eid = 'OPC_UA'
        self.connected = True
        var = self.client.get_node("ns=4;s=|var|DP_PFC_AC500.Application.PFSim.MosaikStatus.Connected")
        var.write_value(ua.DataValue(ua.Variant(self.connected , ua.VariantType.Boolean)))
        return [{'eid': self.eid, 'type': model}]
    
        

    def step(self, time, inputs, max_advance):
        

        time_var = self.client.get_node("ns=4;s=|var|DP_PFC_AC500.Application.PFSim.MosaikStatus.SimTime")
        time_var.write_value(ua.DataValue(ua.Variant(time , ua.VariantType.Int16)))
        

        data = inputs.get(self.eid, {})
        for attr, values in data.items():
             
             
             for src, value in values.items():
                
                full_path = src.split('\\')
                terminal = full_path[1]
                meas_name = full_path[3].split('.')[0]
                meas_type = full_path[3].split('.')[1]
                
                if terminal.startswith('Ext_Term'):
                    opc_path = "ns=4;s=|var|DP_PFC_AC500.Application.PFSim." + terminal.lstrip('Ext_') + "." + meas_name
                else:
                    opc_path = "ns=4;s=|var|DP_PFC_AC500.Application.PFSim." + meas_name
                
                if meas_type == 'StaSwitch':
                    opc_path = opc_path + '.isClosed'
                    opc_value = ua.DataValue(ua.Variant(value, ua.VariantType.Boolean))
                else:
                    opc_value = ua.DataValue(ua.Variant(value, ua.VariantType.Float))
                var = self.client.get_node(opc_path)
                var.write_value(opc_value)
                self.opcua_paths.append(opc_path)

        
        return time + self.step_size
    
    def get_data(self, outputs):

        

        # Init the data dictonary
        data = {}
        opc_path = self.opc_pfsim_path
        # Loop over the entity id for requested data
        for eid, attrs in outputs.items():
            data[eid] = {}
            for attr in attrs:
                var = self.client.get_node(opc_path + attr)
                data[eid][attr] = int(var.read_value() is True)
        return data

    def finalize(self):
        # reset OPC UA commnication status
        self.connected = False
        var = self.client.get_node("ns=4;s=|var|DP_PFC_AC500.Application.PFSim.MosaikStatus.Connected")
        var.write_value(ua.DataValue(ua.Variant(self.connected , ua.VariantType.Boolean)))

        self.client.disconnect()


if __name__ == '__main__':
    mosaik_api_v3.start_simulation(OPC_UA_Collector())