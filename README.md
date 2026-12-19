# PowerFactory ↔ PLC co-simulation

Hardware-in-the-loop **co-simulation** that lets a **real ABB AC500 PLC** control a **simulated power grid** in **DIgSILENT PowerFactory**. The two are coupled over **OPC UA** and orchestrated by the **Mosaik** co-simulation framework, so control and protection logic can be tested against realistic grid behaviour before it touches real equipment.

![Communication overview](img/comm_desc.drawio.png)

## How it works
At each simulation step:
1. PowerFactory (RMS simulation) computes the grid state.
2. Measurements (P, Q, V, I, switch positions) are written to the PLC over OPC UA.
3. The AC500 runs its control and protection logic.
4. Setpoints and switch commands are read back and applied to the grid model.

## Repository layout
| Path | Content |
|---|---|
| `DP_PFC_Python/main.py` | Mosaik scenario: starts simulators, connects grid elements to the PLC |
| `DP_PFC_Python/mosaik_pf/rms_sim.py`, `pf_sim.py` | Mosaik adapters for PowerFactory (RMS and load-flow) |
| `DP_PFC_Python/mosaik_pf/powerfactory_tools.py` | helpers on top of the PowerFactory Python API |
| `DP_PFC_Python/mosaik_pf/opc_ua_collector.py` | OPC UA adapter for the AC500 (asyncua) |
| `DP_PFC_Python/mosaik_pf/csv_collector.py` | CSV logger for results |
| `AC500/` | ABB Automation Builder project (AC500 V3) with the controller logic and OPC UA server |
| `img/` | architecture and data-flow diagrams |

## Requirements
- DIgSILENT PowerFactory 2023 with the Python API (path set in `main.py`)
- Python 3.11, [Poetry](https://python-poetry.org/) (`cd DP_PFC_Python && poetry install`)
- ABB AC500 V3 PLC (or the Automation Builder simulator) reachable over OPC UA (default `opc.tcp://192.168.1.10:4840`)

## Run
```bash
cd DP_PFC_Python
poetry run python main.py
```

## Tech
Python · Mosaik · DIgSILENT PowerFactory · OPC UA (asyncua) · ABB AC500 V3 · IEC 61131-3

Case study: [janksenak.dev](https://janksenak.dev)
