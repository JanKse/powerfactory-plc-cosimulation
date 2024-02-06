"""
A simple data collector that prints all data when the simulation finishes.

"""
import collections
import pprint
import mosaik_api_v3
from mosaik_pf import powerfactory_tools
import sys
import os
import logging
import mosaik.exceptions
import arrow
POWERFACTORY_PATH = r"C:\\Program Files\\DIgSILENT\\PowerFactory 2023 SP5"
os.environ["PATH"] = POWERFACTORY_PATH + ";" + os.environ["PATH"]
sys.path.append(POWERFACTORY_PATH + "\\Python\\3.11")

import powerfactory


logger = logging.getLogger('powerfactory.mosaik')
META = {
    'models': {
        'ElmNet' : {
            'public': True,
            'params': ['loc_name'],
            'attrs': [],
        },
    }
}



class PF_Sim(mosaik_api_v3.Simulator):
    def __init__(self):
        super().__init__(META)
    
        self.entities = {}  # Maps EIDs to model instances/entities
        # Set the default step sizes
        self.step_size = 1 #s
        # Set the default referenze time
        self._ref_date_time = None
        # Set the studdy case to none by default
        self.study_case = None
        # Set the command object to none as default
        self._command = None

        self.pf = None

        # # Default RMS Options
        # self.sim_options = {
        #     "iopt_sim" : "rms",
        #     "ipot_net" : "sym",
        #     "dtgrd" : 0.01,
        #     "dtout" : 0.01,
        #     "tstart": 0,
        # }

        #  # Default LDF Options
        # self.ldf_options = {
        #     "iopt_net" : 0,
        # }

        # Init Power Facotry
        self._activate_power_factory()

    @property
    def ref_date_time(self):
        return self._ref_date_time

    @ref_date_time.setter
    def ref_date_time(self,value):
        self._ref_date_time = arrow.get(value)

    @property
    def sim_step_size(self):
        return self.sim_options.get("dtgrd",float('nan'))

    @sim_step_size.setter
    def sim_step_size(self,value):
        self.sim_options["dtgrd"]=value
        self.sim_options["dtout"]=value

    def init(self, sid, options, project_name):
        # Set the Simulation Options
        
        # if options is not None:
        #     for attr, value in options.items():
        #         if value is not None:

        #             if isinstance(getattr(self, attr),dict):
        #                 oldvalue = getattr(self,attr)
        #                 oldvalue.update(value)
        #                 value = oldvalue
        #             setattr(self, attr,value)


        # Activate project in powerfactory
        self._activate_project(project_name)
        # Activate the study case
        self._activate_study_case()

        
        # Sync the ref_case_time
        if self.ref_date_time is None:
            self.ref_date_time = self._get_case_time()
        else:
            self._set_case_time(0)

        # Get the calculation command
        self._get_command()
        logger.debug("Simulation will be done on project: %s with study case: %s and reference date: %s",project_name, self.study_case, self.ref_date_time)

        # Extend the META dict with all relevant Models
        models = self.pf.relevant_models_names()
        for model in models:
            attrs = powerfactory_tools.attributes_for_model(model)
            if model == 'ElmNet':
                self.meta['models'][model]['attrs'] = attrs
            else:
                self.meta['models'][model] = {
                    'public': False,
                    'params': [],
                    'attrs':attrs,
                }
        
      
        return self.meta

    def create(self, num, model, loc_name):
        """ Create Methods for the mosiak api

        Map entities within the PowerFactory Modell to Mosaik. It is only allowed
        to create a ElmNet Modell. Within the ElmNet enitity all relevant
        objects are added as children.

        Args:
            num: Number of entities to map. It has to be one
            model: The name of the model to map. It has to be 'ElmNet'
            loc_name: The name of the ElmNet to map

        Returns:
            The created entities
        """
        
        entities = []
        children_entities = []

        if model != 'ElmNet':
            raise Exception("You can only create a ElmNet Modell")
        
        grid = self.pf.get_grid(loc_name)
        children = grid.children_elements()

        # Create entities for all grid elements
        for child in children:
            children_entities.append({'eid': child.unique_name(),'type': child.GetClassName()})
         # Create the gird entity
        entities.append({'eid': grid.unique_name(), 'type': model, 'children': children_entities})
        return entities

    def step(self, mosaik_time, inputs, max_advance):
        """ rms step methods for the mosiak api

        It will set the inputs to the entities by creating a simulation event
        And run a rms simulation until the end of the step

        Args:
            mosaik_time: The relative simulation time in secounds
            inputs: The inputs to the elements

        Returns:
            The next relative simulation time

        """

        for eid, attrs in inputs.items():
            # Get PF element
            element = self.pf.element_with_unique_name(eid)

            # Set the attribes of the elements
            for attr, sources in attrs.items():
                new_value = sum(sources.values()) # We not care about the sources
                event = self._events.CreateObject('EvtParam','mosaik')
                event.SetAttribute('p_target',element)
                event.SetAttribute('hrtime',0)
                event.SetAttribute('mtime',0)
                event.SetAttribute('time',mosaik_time)
                event.SetAttribute('variable',attr)
                event.SetAttribute('value',str(new_value))
                event.Execute()

        self._run_step(mosaik_time)

        #When we want to do the next simulation step
        return mosaik_time + self.step_size
    
    def _run_step(self, mosaik_time):
        """Private method to run a simulation step

        This method sets a new stop time for the rms simulation and runs then the
        simulation.

        """
        self._set_sim_stop_time(mosaik_time)
        result = self._command.Execute()
        if result != 0:
            logger.error('Calculation %s failed',self._command.loc_name)
            raise mosaik.exceptions.SimulationError("RMS simulation failed")

    def finalize(self):
        """ Finalize mehtode of the Simulator

        Finalize the simulator. It reset the case time in power factory to the
        ref_case_time

        """
        # Reset the case time in PowerFacotory
        self._set_case_time(0)
        self.pf.Show()
    
    def get_data(self, outputs):
        """ Get_date method of the mosaik api

        It returns the requestet data

        Args:
            outputs: Dict of eids and attributes to output

        Returns:
            A dict of eids, attributes and corresponding values

        """

        # The outputs parameter can look like this
        # {
        #     'Load1.ElmLod': ['plini'],
        #     'Load2.ElmLod': ['plini'],
        # }

        # Init the data dictonary
        data = {}
        # Loop over the entity id for requested data
        for eid, attrs in outputs.items():
            element = self.pf.element_with_unique_name(eid)
            data[eid] = {}
            for attr in attrs:
                try:
                    data[eid][attr] = element.GetAttribute(attr)
                except AttributeError:
                    logger.error("Element %s has no Attribute %s, replacing the value with NaN",eid,attr)
                    data[eid][attr] = float('nan')
        
        return data

    def _get_case_time(self):
        """ Private Mehtode to get the case time from PowerFactory
        Returns the study case time of PowerFactory
        Returns:
            arrow.Arrow object with the study case time
        """
        #Get the study case
        case = self.pf.GetActiveStudyCase()
        if case is None:
            raise Exception("No study case being currently active")
        
        dt_float = case.GetAttribute('iStudyTime')
        return arrow.get(dt_float).to('local')

    def _set_sim_stop_time(self,mosaik_time):
        """ Private method to set the simulatio stop time.

        This method set the simulation stop time, which is the time when the
        rms simulation should interrupt to get new data from mosaik. The stop time
        is set to the current mosaik_time+step_size.

        Args:
            mosaik_time: the current relative simualation time

        Returns:
            None

        """
        self._command.tstop = mosaik_time+self.step_size
    
    def _set_case_time(self,mosaik_time):
        """ Private Mehtode to set the case time in PowerFactory
        It set the case time in PowerFacotory to the given relavtive simulation
        and the ref_date_time
        Args:
            mosaik_time: the current relative simualation time
        Returns:
            None
        """
        # Get the study case
        case = self.pf.GetActiveStudyCase()
        if case is None:
            raise Exception("No study case being currently active")
        # Calculate the resulting date
        
        dt = self.ref_date_time.replace(second=+mosaik_time)
        
        # set the time with the unix time stamp
        case.SetStudyTime(dt.float_timestamp)

    def _activate_power_factory(self):
        """
        Isnt possible with opened GUI app
        """
        self.pf = powerfactory.GetApplication()
    
        if self.pf is None:
            raise Exception("Starting PowerFactory application in engine mode failed")

        self.pf.Hide()
        self.pf.EchoOff()

    def _activate_project(self, project_name:str):
        if project_name is None:
            raise Exception("You have to provide the project_name for PowerFactory")
        success = self.pf.ActivateProject(project_name)

        if  success == 1:
            raise Exception("Project can not be found or activated.")
        
    def _activate_study_case(self):
        # Activate the study case
        if self.study_case is None:
            # If there is no study_case given get the current study case
            case = self.pf.GetActiveStudyCase()
            self.study_case = case.loc_name
        else:
            cases = self.pf.GetProjectFolder('study').GetChildren(0,'%s.IntCase' % self.study_case)
            if cases is None:
                raise Exception("There is no study case with the name %s in your PowerFactory project" % self.study_case)
            else:
                case = cases[0]
                case.Activate()

    def _get_command(self):
        """Private method to get the requierd simulation object

        For the RMS Simulation it gets the IncCom and the SimCom Objects from
        the study case.

        Returns:
            The powerfacotry.DataObejct with the command

        """
        self._command = self.pf.GetFromStudyCase("ComSim")
        self._inc_command = self.pf.GetFromStudyCase("ComInc")
        self._ldf_command = self.pf.GetFromStudyCase("ComLdf")
        return self._command


if __name__ == '__main__':
    mosaik_api_v3.start_simulation(PF_Sim())