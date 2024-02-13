"""
A simple data collector that prints all data when the simulation finishes.

"""
import collections
import pprint
from ctypes import c_int16
import mosaik_api_v3
from asyncua.sync import Client
from asyncua import ua
META = {
    'models': {
        'OPC_UA_Collector': {
            'public': True,
            'any_inputs': True,
            'params': [],
            'attrs': [],
        },
    },
}


class OPC_UA_Collector(mosaik_api_v3.Simulator):
    def __init__(self):
        super().__init__(META)
        self.eid = None
        self.step_size = None
        self.url = None
        self.client = None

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
        return [{'eid': self.eid, 'type': model}]

    def step(self, time, inputs, max_advance):
        var = self.client.get_node("ns=4;s=|var|DP_PFC_AC500.Application.GVLSim.testINT")
        value = ua.DataValue(ua.Variant(time, ua.VariantType.Int16))
   
        var.write_value(value)

        data = inputs.get(self.eid, {})
        # for attr, values in data.items():
        #     print(values)
        #     for src, value in values.items():
        #         self.data[src][attr][time] = value

        return time + self.step_size

    def finalize(self):
        self.client.disconnect()


if __name__ == '__main__':
    mosaik_api_v3.start_simulation(OPC_UA_Collector())