# Imports
import sys
import os
import mosaik
# import mosaik_pf
# from mosaik_pf import mosaik_tools
# from mosaik_pf import powerfactory_tools
import mosaik.util
POWERFACTORY_PATH = r"C:\\Program Files\\DIgSILENT\\PowerFactory 2023 SP5"
os.environ["PATH"] = POWERFACTORY_PATH + ";" + os.environ["PATH"]
sys.path.append(POWERFACTORY_PATH + "\\Python\\3.11")

# import powerfactory



if __name__ == "__main__":

    testing_project = ['mosaik_example', 'Nine Bus System OPC', 'Nine Bus System OPC(2)']

 

    SIM_CONFIG = {
        'PF_Sim': {
            'cmd': '%(python)s mosaik_pf//rms_sim.py %(addr)s',
        },
        'Collector': {
        'cmd': '%(python)s mosaik_pf//collector.py %(addr)s',
        }
    }

    END = 100  # 1 day

    # Tests



    # pf = powerfactory.GetApplication()
    
    # if pf is None:
    #     raise Exception("Starting PowerFactory application in engine mode failed")

    # pf.Hide()
    # pf.EchoOff()

    # project_name = testing_project[1]
    # if project_name is None:
    #     raise Exception("You have to provide the project_name for PowerFactory")
    # success = pf.ActivateProject(project_name)

    # if  success == 1:
    #     raise Exception("Project can not be found or activated.")
    
    # study_case = None
    # # Activate the study case
    # if study_case is None:
    #      # If there is no study_case given get the current study case
    #     case = pf.GetActiveStudyCase()
    #     study_case = case.loc_name
    # else:
    #     cases = pf.GetProjectFolder('study').GetChildren(0,'%s.IntCase' % study_case)
    #     if cases is None:
    #         raise Exception("There is no study case with the name %s in your PowerFactory project" % study_case)
    #     else:
    #         case = cases[0]
    #         case.Activate()


    # element = pf.element_with_unique_name("Nine_Bus\Bus 1.ElmTerm")
    # print(element)
    # print(element.GetAttribute('m:fehz'))
    

    # Create World, increase timeout for power-factory
    world = mosaik.World(SIM_CONFIG, {'start_timeout':60})
    
    pfsim = world.start('PF_Sim', project_name=testing_project[1], options={'step_size': 10, 'sim_step_size': 0.01})
    collector = world.start('Collector', step_size=10)
    
    Net = pfsim.ElmNet(loc_name='Nine_Bus')
    terminals = Net.children_of_model('ElmTerm')
    loads = Net.children_of_model('ElmLod')
    Last1 = loads[0]
    monitor = collector.Monitor()

    world.connect(Last1,monitor,"m:P:bus1")
    mosaik.util.connect_many_to_one(world,terminals, monitor, 'm:U')
    world.run(until=END)
    
    

