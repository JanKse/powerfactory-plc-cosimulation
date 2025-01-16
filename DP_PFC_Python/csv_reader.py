import pandas as pd
import matplotlib.pyplot as plt
import math
import numpy as np


def plotPowers(power, settings):

    fig, axs = plt.subplots(3, figsize=(15, 10))
    
    fig.tight_layout()
    fig.suptitle('Merania výkonov', size=20)
    df[power[0]].plot(ax=axs[0])

    axs[0].set_ylabel(settings[0]['y'],size=16)
    axs[0].set_xlabel(settings[0]['x'], size=16)
    axs[0].legend(settings[0]['legend'], loc='center left',fontsize=16)

    df[power[1]].plot(ax=axs[1])

    axs[1].set_ylabel(settings[1]['y'],size=16)
    axs[1].set_xlabel(settings[1]['x'],size=16)
    
    axs[1].legend(settings[1]['legend'], loc='center left',fontsize=16)

    dfAS = np.sqrt(np.power(df[power[0][0]],2) + np.power(df[power[1][0]],2))
    dfBS = np.sqrt(np.power(df[power[0][1]],2) + np.power(df[power[1][1]],2))
    dfCS = np.sqrt(np.power(df[power[0][2]],2) + np.power(df[power[1][2]],2))
    dfAS.plot(ax=axs[2])
    dfBS.plot(ax=axs[2])
    dfCS.plot(ax=axs[2])
    
    axs[2].set_ylabel(settings[2]['y'],size=16)
    axs[2].set_xlabel(settings[2]['x'],size=16)
    axs[2].legend(settings[2]['legend'], loc='center left',fontsize=16)
    plt.subplots_adjust( 
                    top=0.94, 
                    hspace=0.5,
                    left=0.06,
                    bottom=0.06)
   
    axs[0].xaxis.set_tick_params(labelsize=12)
    axs[1].xaxis.set_tick_params(labelsize=12)
    axs[2].xaxis.set_tick_params(labelsize=12)

    axs[0].yaxis.set_tick_params(labelsize=12)
    axs[1].yaxis.set_tick_params(labelsize=12)
    axs[2].yaxis.set_tick_params(labelsize=12)
    plt.show()
    
def plotUI(UI,settings):
    fig, axs = plt.subplots(2, figsize=(15, 10))
    fig.tight_layout()
    fig.suptitle('RMS Meranie El. napätia a prúdu', size=20)
    df[UI[0]].plot(ax=axs[0])
    axs[0].set_ylabel(settings[0]['y'], size=16)
    axs[0].set_xlabel(settings[0]['x'], size=16)
   
    axs[0].legend(settings[0]['legend'], loc='center left',fontsize=16)

    df[UI[1]].plot(ax=axs[1])

    axs[1].set_ylabel(settings[1]['y'], size=16)
    axs[1].set_xlabel(settings[1]['x'], size=16)
    
    axs[1].legend(settings[1]['legend'], loc='center left',fontsize=16)

    plt.subplots_adjust( 
                    top=0.94, 
                    hspace=0.5,
                    left=0.06,
                    bottom=0.06)
   
    axs[0].xaxis.set_tick_params(labelsize=12)
    axs[1].xaxis.set_tick_params(labelsize=12)
  

    axs[0].yaxis.set_tick_params(labelsize=12)
    axs[1].yaxis.set_tick_params(labelsize=12)
    plt.show()

def plotPF(power, settings):
    fig, axs = plt.subplots(2, figsize=(15, 10))
    fig.tight_layout()
    fig.suptitle(settings['title'], size=20)

    dfAS = np.sqrt(np.power(df[power[0][0]],2) + np.power(df[power[1][0]],2))
    dfBS = np.sqrt(np.power(df[power[0][1]],2) + np.power(df[power[1][1]],2))
    dfCS = np.sqrt(np.power(df[power[0][2]],2) + np.power(df[power[1][2]],2))

    pfA = df[power[0][0]] / dfAS
    pfB = df[power[0][1]] / dfBS
    pfC = df[power[0][2]] / dfCS

    pfA.plot(ax=axs[0])

    SP1 = np.ones(602) * 0.94
    # SP2 = np.ones(602) * 0.925
    # SP3 = np.ones(602) * 0.9

    axs[0].plot(SP1, '--')
    # axs[0].plot(SP2, '--')
    # axs[0].plot(SP3, '--')
    axs[0].set_ylabel(settings['y'], size=16)
    axs[0].set_xlabel(settings['x'], size=16)
    axs[0].legend([r'$cos(\phi)_{Terminal A}$', r'$SP_{1}=0,94$'], loc='center left',fontsize=16)

    pfB.plot(ax=axs[1])
    pfC.plot(ax=axs[1])
    axs[1].set_ylabel(settings['y'], size=16)
    axs[1].set_xlabel(settings['x'], size=16)
    axs[1].legend([r'$cos(\phi)_{Terminal B}$', r'$cos(\phi)_{Terminal C}$'], loc='center left',fontsize=16)

    plt.subplots_adjust( 
                    top=0.94, 
                    hspace=0.5,
                    left=0.06,
                    bottom=0.06)
   

    axs[0].xaxis.set_tick_params(labelsize=12)
    axs[1].xaxis.set_tick_params(labelsize=12)
  

    axs[0].yaxis.set_tick_params(labelsize=12)
    axs[1].yaxis.set_tick_params(labelsize=12)
 

    plt.show()


def plotCompStep(steps, settings):
        fig, axs = plt.subplots(2, figsize=(15, 10))
        fig.tight_layout()
        fig.suptitle(settings['title'], size=20)

        df[steps[0]].plot(ax=axs[0])
        df[steps[1]].plot(ax=axs[0])
        df[steps[2]].plot(ax=axs[0])

        axs[0].set_ylabel('Stav',size=16)
        axs[0].set_xlabel(settings['x'],size=16)
        axs[0].set_ylim([0, 2])
        axs[0].legend(['Kompenzačný stupeň 1','Kompenzačný stupeň 2','Kompenzačný stupeň 3'], loc='center left',fontsize=16)
        axs[0].set_yticklabels(['Otvorený', '','Zatvorený',''])
        axs[0].xaxis.set_tick_params(labelsize=12)
        axs[0].yaxis.set_tick_params(labelsize=12)
        df[steps[3]].plot(ax=axs[1])
        df[steps[4]].plot(ax=axs[1])
        df[steps[5]].plot(ax=axs[1])

        axs[1].set_ylabel('Stav',size=16)
        axs[1].set_xlabel(settings['x'],size=16)
        axs[1].set_ylim([0, 2])
        axs[1].legend(['Kompenzačný stupeň 4','Kompenzačný stupeň 5','Kompenzačný stupeň 6',], loc='center left',fontsize=16)
        axs[1].set_yticklabels(['Otvorený','', 'Zatvorený',''])
        axs[1].yaxis.set_tick_params(labelsize=12)
        axs[1].yaxis.set_tick_params(labelsize=12)

        # df[steps[6]].plot(ax=axs[2])

        # axs[2].set_ylabel('Stav',size=16)
        # axs[2].set_xlabel(settings['x'],size=16)
        # axs[2].set_ylim([0, 2])
        # axs[2].legend(['Kompenzačný stupeň 7'], loc='center left',fontsize=16)
        # axs[2].set_yticklabels(['Otvorený','' ,'Zatvorený',''])
        # axs[2].yaxis.set_tick_params(labelsize=12)
        # axs[2].yaxis.set_tick_params(labelsize=12)
        
        plt.subplots_adjust( 
                    top=0.94, 
                    hspace=0.5,
                    left=0.09,
                    bottom=0.06)
   
        plt.show()

if __name__ == "__main__":



    df = pd.read_csv('C:\\Projects\\DP_PFC\\DP_PFC_Python\\results2.csv')
    TermAP = 'RMS_Sim-0.Grid\Ext_TerminalA\Cub_9\ExtPMeas.StaExtpmea-e:Pcal'
    TermBP = 'RMS_Sim-0.Grid\Ext_TerminalB\Cub_3\ExtPMeas.StaExtpmea-e:Pcal'
    TermCP = 'RMS_Sim-0.Grid\Ext_TerminalC\Cub_2\ExtPMeas.StaExtpmea-e:Pcal'
    TermAQ = 'RMS_Sim-0.Grid\Ext_TerminalA\Cub_9\ExtQMeas.StaExtqmea-e:Qcal'
    TermBQ = 'RMS_Sim-0.Grid\Ext_TerminalB\Cub_3\ExtQMeas.StaExtqmea-e:Qcal'
    TermCQ = 'RMS_Sim-0.Grid\Ext_TerminalC\Cub_2\ExtQMeas.StaExtqmea-e:Qcal'
    TermAU = 'RMS_Sim-0.Grid\Ext_TerminalA\Cub_9\ExtVoltageMeas.StaExtvmea-e:Ucal'
    TermBU = 'RMS_Sim-0.Grid\Ext_TerminalB\Cub_3\ExtVoltageMeas.StaExtvmea-e:Ucal'
    TermCU = 'RMS_Sim-0.Grid\Ext_TerminalC\Cub_2\ExtVoltageMeas.StaExtvmea-e:Ucal'
    TermAI = 'RMS_Sim-0.Grid\Ext_TerminalA\Cub_9\ExtCurrentMeas.StaExtimea-e:IMagncal'
    TermBI = 'RMS_Sim-0.Grid\Ext_TerminalB\Cub_3\ExtCurrentMeas.StaExtimea-e:IMagncal'
    TermCI = 'RMS_Sim-0.Grid\Ext_TerminalC\Cub_2\ExtCurrentMeas.StaExtimea-e:IMagncal'
    TermCK03 = 'RMS_Sim-0.Grid\Ext_SWG-PROC 400V\Cub_15\TerminalC_Compensation[3].StaSwitch-e:isclosed'
    TermCK04 = 'RMS_Sim-0.Grid\Ext_SWG-PROC 400V\Cub_16\TerminalC_Compensation[4].StaSwitch-e:isclosed'
    TermCK05 = 'RMS_Sim-0.Grid\Ext_SWG-PROC 400V\Cub_17\TerminalC_Compensation[5].StaSwitch-e:isclosed'
    TermCK06 = 'RMS_Sim-0.Grid\Ext_SWG-PROC 400V\Cub_18\TerminalC_Compensation[6].StaSwitch-e:isclosed'
    TermCK01 = 'RMS_Sim-0.Grid\Ext_SWG-PROC 400V\Cub_6\TerminalC_Compensation[1].StaSwitch-e:isclosed'
    TermCK02 = 'RMS_Sim-0.Grid\Ext_SWG-PROC 400V\Cub_6(1)\TerminalC_Compensation[2].StaSwitch-e:isclosed'
    TermBK07 = 'RMS_Sim-0.Grid\Ext_SWG-UTIL 400V\Cub_11\TerminalB_Compensation[7].StaSwitch-e:isclosed'
    TermBK01 = 'RMS_Sim-0.Grid\Ext_SWG-UTIL 400V\Cub_13\TerminalB_Compensation[1].StaSwitch-e:isclosed'
    TermBK02 = 'RMS_Sim-0.Grid\Ext_SWG-UTIL 400V\Cub_15\TerminalB_Compensation[2].StaSwitch-e:isclosed'
    TermBK03 = 'RMS_Sim-0.Grid\Ext_SWG-UTIL 400V\Cub_15(1)\TerminalB_Compensation[3].StaSwitch-e:isclosed'
    TermBK04 = 'RMS_Sim-0.Grid\Ext_SWG-UTIL 400V\Cub_15(2)\TerminalB_Compensation[4].StaSwitch-e:isclosed'
    TermBK06 = 'RMS_Sim-0.Grid\Ext_SWG-UTIL 400V\Cub_18\TerminalB_Compensation[6].StaSwitch-e:isclosed'
    TermBK05 = 'RMS_Sim-0.Grid\Ext_SWG-UTIL 400V\Cub_19\TerminalB_Compensation[5].StaSwitch-e:isclosed'
    TermACB01 = 'RMS_Sim-0.Grid\Ext_TerminalA\Cub_9\ExtSwitch.StaSwitch-e:isclosed'
    TermBCB01 = 'RMS_Sim-0.Grid\Ext_TerminalB\Cub_3\ExtSwitch.StaSwitch-e:isclosed'
    TermCCB01 = 'RMS_Sim-0.Grid\Ext_TerminalC\Cub_2\ExtSwitch.StaSwitch-e:isclosed'
    TermAK01 = 'RMS_Sim-0.Grid\Ext_TerminalD\Cub_2\TerminalA_Compensation[1].StaSwitch-e:isclosed'
    Term_P_Settings = { 'x':'Simulačný krok', 
                        'y':'Činný výkon P [kW]', 
                        'title': 'Meranie činných výkonov',
                        'legend':[r'$P_{Terminal A}$', r'$P_{Terminal B}$', r'$P_{Terminal C}$']
                        }


    Term_Q_Settings = { 'x':'Simulačný krok', 
                        'y':'Jalový výkon Q [kVar]', 
                        'title': 'Meranie jalových výkonov',
                        'legend':[r'$Q_{Terminal A}$', r'$Q_{Terminal B}$', r'$Q_{Terminal C}$']
                        }

    Term_S_Settings = { 'x':'Simulačný krok', 
                        'y':'Zdanlivý výkon S [kVA]', 'title': 
                        'Meranie zdanlivých výkonov',
                        'legend':[r'$S_{Terminal A}$', r'$S_{Terminal B}$', r'$S_{Terminal C}$']
                        }


    Term_PF_Settings = {   'x':'Simulačný krok', 
                            'y':r'Účinník $cos(\phi)$ [-]', 
                            'title': 'Meranie účinníkov',
                            'legend':[r'$cos(\phi)_{Terminal A}$', r'$cos(\phi)_{Terminal B}$', r'$cos(\phi)_{Terminal C}$']
                            }


    Term_I_Settings = { 'x':'Simulačný krok', 
                        'y':'El. Prúd I [kA]', 
                        'title': 'Merania El. Prúdov',
                        'legend':[r'$I_{Terminal A}$', r'$I_{Terminal B}$', r'$I_{Terminal C}$']}
   

    Term_U_Settings = { 'x':'Simulačný krok', 
                        'y':'El. Napätie U [kV]', 
                        'title': 'Merania El. Napätí',
                        'legend':[r'$U_{Terminal A}$', r'$U_{Terminal B}$', r'$U_{Terminal C}$']}
    
    TermA_Comp_Settings = { 'x':'Simulačný krok', 
                        'y':['Komp. Stupeň 1'], 
                        'title': 'Stav kompenzačných stupňov na termináli A',
                        'legend':[r'$U_{Terminal A}$', r'$U_{Terminal B}$', r'$U_{Terminal C}$'],
                        'count': 1,
                        'config':[300]}
    
    TermB_Comp_Settings = { 'x':'Simulačný krok', 
                        'y':['Komp. Stupeň 1','Komp. Stupeň 2','Komp. Stupeň 3','Komp. Stupeň 4','Komp. Stupeň 5','Komp. Stupeň 6','Komp. Stupeň 7'],  
                        'title': 'Stav kompenzačných stupňov na termináli B',
                        'legend':[r'$U_{Terminal A}$', r'$U_{Terminal B}$', r'$U_{Terminal C}$'],
                        'count': 7,
                        'config':[50,50,50,50,50,25,25]}
    
    TermC_Comp_Settings = { 'x':'Simulačný krok', 
                        'y':['Komp. Stupeň 1','Komp. Stupeň 2','Komp. Stupeň 3','Komp. Stupeň 4','Komp. Stupeň 5','Komp. Stupeň 6'], 
                        'title': 'Stav kompenzačných stupňov na termináli C',
                        'legend':[r'$U_{Terminal A}$', r'$U_{Terminal B}$', r'$U_{Terminal C}$'],
                        'count': 6,
                        'config':[50,50,50,25,12.5,12.5]}
    


    # plotPowers([[TermAP, TermBP, TermCP], [TermAQ, TermBQ, TermCQ]], [Term_P_Settings,Term_Q_Settings, Term_S_Settings])
    # plotUI([[TermAU, TermBU, TermCU], [TermAI, TermBI, TermCI]], [Term_U_Settings,Term_I_Settings])
    # plotPF([[TermAP, TermBP, TermCP], [TermAQ, TermBQ, TermCQ]], Term_PF_Settings)
    # plotCompStep([TermAK01], TermA_Comp_Settings)
    # plotCompStep([TermBK01,TermBK02,TermBK03,TermBK04,TermBK05,TermBK06,TermBK07], TermB_Comp_Settings)
    plotCompStep([TermCK01,TermCK02,TermCK03,TermCK04,TermCK05,TermCK06], TermC_Comp_Settings)