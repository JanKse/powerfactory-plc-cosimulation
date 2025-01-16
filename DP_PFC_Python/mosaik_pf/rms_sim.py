from mosaik_pf.pf_sim import PF_Sim


import mosaik_api_v3
import mosaik.exceptions
import logging

logger = logging.getLogger('powerfactory.mosaik')
class PowerFactoryRMSSimulator(PF_Sim):
    def __init__(self):
        """Constructor of the PowerFactoryRMSSimulator
        """
        
        #Init the super method
        super().__init__()

        #Set the default step sizes
        self.step_size = 1 #s

        #Default RMS Options
        self.sim_options = {
            'iopt_sim' : 'rms',
            'iopt_net' : 'sym',
            'iopt_real' : 1,
            'dtgrd' : 0.1,
            'dtout' : 0.1,
            'tstart': -0.1,
        }

        #Default LDF Options
        self.ldf_options = {
            'iopt_net' : 0,
        }

        #Init the Inc Command, will be set by the _get_command method
        self._inc_command = None
        #Init the LDF command, will be set by the _get_command method
        self._ldf_command = None

        #Init the Events Object
        self._events = None

    @property
    def sim_step_size(self):
        return self.sim_options.get("dtgrd",float('nan'))

    @sim_step_size.setter
    def sim_step_size(self,value):
        self.sim_options["dtgrd"]=value
        self.sim_options["dtout"]=value

    def init(self, sid, project_name, time_resolution,options=None):
        """
        Init method for the Mosaik interface
        """
        super().init(sid=sid,project_name=project_name,options=options, time_resolution=time_resolution)

        #Set the  inc options in the study case
        for attr, value in self.sim_options.items():
            self._inc_command.SetAttribute(attr,value)
        
        logger.debug('RMS Simulation will be calculated for %d seconds with a internal step size of %d seconds',self.step_size,self.sim_step_size)

        result = self._inc_command.Execute()
        if result != 0:
            logger.error('Calculation %s failed',self._command.loc_name)
            raise mosaik.exceptions.SimulationError("Calculation of initial values failed")
        
        #Get the event object end delete old mosaik events
        self._events = self.pf.GetFromStudyCase("IntEvt")
        
        mosaik_events = self._events.GetChildren(0,'mosaik*')

        for event in mosaik_events:
            event.Delete()
        return self.meta #pylint: disable=E1101

    def step(self, mosaik_time, inputs, max_advance):
        """
        RMS step methods for the mosiak api
        """
       
        for eid, attrs in inputs.items():
            
            #Get PF element
            element = self.pf.element_with_unique_name(eid)
            #Set the attribes of the elements
            for attr, sources in attrs.items():
                new_value = sum(sources.values()) # We not care about the sources
                
                event = self._events.CreateObject('EvtSwitch','mosaik')
                event.SetAttribute('p_target',element)
                event.SetAttribute('hrtime',0)
                event.SetAttribute('mtime',0)
                event.SetAttribute('time',mosaik_time)
                event.SetAttribute('i_switch',new_value)
                #event.SetAttribute('value',str(new_value))
                event.Execute()

        self._run_step(mosaik_time)

        #When we want to do the next simulation step
        return mosaik_time + self.step_size


    def _get_command(self):
        """
        Private method to get the requierd simulation object
        """
        self._command = self.pf.GetFromStudyCase("ComSim")
        self._inc_command = self.pf.GetFromStudyCase("ComInc")
        self._ldf_command = self.pf.GetFromStudyCase("ComLdf")
        return self._command
    
    def _run_step(self, mosaik_time):
        """
        Private method to run a simulation step
        """
        self._set_sim_stop_time(mosaik_time)
        result = self._command.Execute()
        if result != 0:
            logger.error('Calculation %s failed',self._command.loc_name)
            raise mosaik.exceptions.SimulationError("RMS simulation failed")
        

    def _set_sim_stop_time(self,mosaik_time):
        """ 
        Private method to set the simulatio stop time.
        """
        self._command.tstop = mosaik_time+self.step_size

# Make it executable
if __name__ == '__main__':
    mosaik_api_v3.start_simulation(PowerFactoryRMSSimulator())