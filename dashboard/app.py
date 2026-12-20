import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
import sys
import os
sys.path.append(
    os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            ".."
        )
    )
)

from simulation.factory import Factory
from simulation.simulator import Simulator

# ======================================================
# PAGE CONFIG
# ======================================================

st.set_page_config(
    page_title="Manufacturing Digital Twin",
    layout="wide"
)

st.title("🏭 Manufacturing Digital Twin")

# ======================================================
# SESSION STATE
# ======================================================

defaults = {
    "factory": None,
    "simulator": None,
    "history": [],
    "snapshot_index": 0,
    "playing": False,
    "speed": 1.0,
    "simulation_loaded": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ======================================================
# SIDEBAR
# ======================================================

st.sidebar.header("⚙ Factory Configuration")

component_name = st.sidebar.text_input(
    "Component Name",
    "Bolt"
)

quantity = st.sidebar.number_input(
    "Quantity",
    min_value=1,
    value=100
)

operation_types = [

    "Turning",
    "Milling",
    "Drilling",
    "Grinding",
    "Threading",
    "Heat Treatment"

]

selected_operations = st.sidebar.multiselect(
    "Operations",
    operation_types
)

operations = []

for operation in selected_operations:

    st.sidebar.subheader(operation)

    machines = st.sidebar.number_input(
        f"{operation} Machines",
        min_value=1,
        value=1,
        key=f"{operation}_machine"
    )

    processing = st.sidebar.number_input(
        f"{operation} Processing Time",
        min_value=1,
        value=5,
        key=f"{operation}_processing"
    )

    condition = st.sidebar.selectbox(
        f"{operation} Condition",
        [
            "New",
            "Good",
            "Average",
            "Poor"
        ],
        key=f"{operation}_condition"
    )

    recovery = st.sidebar.selectbox(
        f"{operation} Recovery",
        [
            "Resume",
            "Restart"
        ],
        key=f"{operation}_recovery"
    )

    operations.append({

        "operation": operation,
        "machines": machines,
        "processing_time": processing,
        "condition": condition,
        "recovery": recovery

    })

run = st.sidebar.button(
    "▶ Run Simulation",
    use_container_width=True
)
# --------------------------------------------------
# RUN SIMULATION
# --------------------------------------------------

if run:

    factory = Factory(
        component_name,
        quantity
    )

    for op in operations:

        factory.add_operation(
            op["operation"],
            op["machines"],
            op["processing_time"],
            op["condition"],
            op["recovery"]
        )

    simulator = Simulator(factory)

    simulator.run()


    st.session_state.factory = factory
    st.session_state.simulator = simulator
    st.session_state.history = simulator.get_history()
    st.session_state.snapshot_index = 0
    st.session_state.simulation_loaded = True

# ==========================================================
# PLAYBACK
# ==========================================================

if st.session_state.simulation_loaded:

    factory = st.session_state.factory
    simulator = st.session_state.simulator
    history = st.session_state.history

    st.divider()

    st.subheader("🎬 Simulation Playback")

    c1, c2, c3, c4 = st.columns([1,1,1,3])

    with c1:

        if st.button("▶ Play", use_container_width=True):
            st.session_state.playing = True

    with c2:

        if st.button("⏸ Pause", use_container_width=True):
            st.session_state.playing = False

    with c3:

        if st.button("⏹ Reset", use_container_width=True):
            st.session_state.snapshot_index = 0
            st.session_state.playing = False

    with c4:

        st.session_state.speed = st.select_slider(

            "Playback Speed",

            options=[0.25,0.5,1,2,4,8],

            value=1

        )

    if len(history) > 0:

        st.session_state.snapshot_index = st.slider(

            "Timeline",

            min_value=0,

            max_value=len(history)-1,

            value=st.session_state.snapshot_index

        )

    if st.session_state.playing:

        if st.session_state.snapshot_index < len(history)-1:

            time.sleep(0.30/st.session_state.speed)

            st.session_state.snapshot_index += 1

            st.rerun()

        else:

            st.session_state.playing=False

    snapshot = history[
        st.session_state.snapshot_index
    ]

    st.success(
        f"Simulation Time : {snapshot['time']} min"
    )

    st.divider()

    st.header("🏭 Live Machine Status")

    machine_cards = snapshot["machines"]

    cols = st.columns(3)

    for index,machine in enumerate(machine_cards):

        with cols[index%3]:

            with st.container(border=True):

                st.subheader(machine["machine_name"])

                st.write(
                    f"Operation : {machine['operation']}"
                )

                st.write(
                    f"Status : {machine['status']}"
                )

                st.write(
                    f"Component : {machine['component']}"
                )

                st.progress(
                    machine["progress"]/100
                )

                st.caption(
                    f"Remaining : {machine['remaining_time']} min"
                )

                st.caption(
                    f"Queue : {machine['queue']}"
                )

                st.caption(
                    f"Temperature : {machine['temperature']} °C"
                )

                st.caption(
                    f"Energy : {round(machine['energy'],2)} kWh"
                )
    

    # ==========================================================
# LIVE KPIs
# ==========================================================

    st.divider()

    st.header("📊 Factory KPIs")

    kpi = snapshot["kpi"]

    col1, col2, col3 = st.columns(3)

    with col1:

     st.metric(
        "Simulation Time",
        f"{snapshot['time']} min"
    )

    with col2:

     st.metric(
        "Throughput",
        f"{kpi['throughput']:.2f} Components/hr"
    )

    with col3:

     st.metric(
        "OEE",
        f"{kpi['oee']:.2f} %"
    )

    col4, col5, col6 = st.columns(3)

    with col4:

     st.metric(
        "Energy",
        f"{kpi['energy']:.2f} kWh"
    )

    with col5:

     st.metric(
        "Utilization",
        f"{kpi['utilization']:.2f} %"
    )

    with col6:

     st.metric(
        "Availability",
        f"{kpi['availability']:.2f} %"
    )
# ==========================================================
# MACHINE DETAILS
# ==========================================================

    st.divider()

    st.header("🏭 Machine Details")

    for machine in snapshot["machines"]:

     icon = "⚫"

     if "Running" in machine["status"]:
        icon = "🟢"

     elif "Breakdown" in machine["status"]:
        icon = "🔴"

     elif "Repair" in machine["status"]:
        icon = "🟠"

     with st.expander(
        f"{icon} {machine['machine_name']}",
        expanded=False
    ):

        c1, c2 = st.columns(2)

        with c1:

            st.metric(
                "Completed",
                machine["completed"]
            )

            st.metric(
                "Utilization",
                f"{machine['utilization']:.2f}%"
            )

            st.metric(
                "Availability",
                f"{machine['availability']:.2f}%"
            )

            st.metric(
                "Breakdowns",
                machine["breakdowns"]
            )

        with c2:

            st.metric(
                "Temperature",
                f"{machine['temperature']} °C"
            )

            st.metric(
                "Max Temperature",
                f"{machine['max_temperature']} °C"
            )

            st.metric(
                "Energy",
                f"{machine['energy']:.2f} kWh"
            )

            st.metric(
                "Repair Time",
                f"{machine['repair_time']} min"
            ) 
    # ==========================================================
# FACTORY ANALYTICS
# ==========================================================

    st.divider()

    st.header("📊 Factory Analytics")

    col1, col2 = st.columns(2)

# ----------------------------------------------------------
# Utilization Gauge
# ----------------------------------------------------------

    with col1:

     util = kpi["utilization"]

     fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=util,
            title={"text":"Average Utilization (%)"},
            gauge={
                "axis":{"range":[0,100]},
                "steps":[
                    {"range":[0,50]},
                    {"range":[50,75]},
                    {"range":[75,100]}
                ]
            }
        )
    )

     fig.update_layout(height=350)

     st.plotly_chart(
        fig,
        use_container_width=True
    )

# ----------------------------------------------------------
# OEE Gauge
# ----------------------------------------------------------

    with col2:

     fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=kpi["oee"],
            title={"text":"Overall Equipment Effectiveness"},
            gauge={
                "axis":{"range":[0,100]},
                "steps":[
                    {"range":[0,60]},
                    {"range":[60,85]},
                    {"range":[85,100]}
                ]
            }
        )
    )

     fig.update_layout(height=350)

     st.plotly_chart(
        fig,
        use_container_width=True
    )

# ==========================================================
# MACHINE UTILIZATION
# ==========================================================

    st.divider()

    st.header("📈 Machine Utilization")

    util_df = pd.DataFrame({

     "Machine":[
        m["machine_name"]
        for m in snapshot["machines"]
     ],

     "Utilization":[
        m["utilization"]
        for m in snapshot["machines"]
     ]

    })

    fig = px.bar(

     util_df,

     x="Machine",

     y="Utilization",

     text="Utilization"

)

    fig.update_traces(textposition="outside")

    st.plotly_chart(
    fig,
    use_container_width=True
    )

# ==========================================================
# TEMPERATURE
# ==========================================================

    st.header("🌡 Machine Temperature")

    temp_df = pd.DataFrame({

     "Machine":[
        m["machine_name"]
        for m in snapshot["machines"]
     ],

     "Temperature":[
        m["temperature"]
        for m in snapshot["machines"]
     ]

     })

    fig = px.bar(

     temp_df,

     x="Machine",

     y="Temperature",
 
     text="Temperature"

     )

    fig.update_traces(textposition="outside")

    st.plotly_chart(
     fig,
     use_container_width=True
    )

# ==========================================================
# ENERGY
# ==========================================================

    st.header("⚡ Energy Consumption")

    energy_df = pd.DataFrame({

     "Machine":[
        m["machine_name"]
        for m in snapshot["machines"]
     ],

     "Energy":[
        m["energy"]
        for m in snapshot["machines"]
     ]

     })

    fig = px.pie(

     energy_df,

     names="Machine",

     values="Energy",

     hole=0.45

     )

    st.plotly_chart(
     fig,
     use_container_width=True
    )

# ==========================================================
# BREAKDOWNS
# ==========================================================

    st.header("🛠 Breakdown Summary")

    break_df = pd.DataFrame({

     "Machine":[
        m["machine_name"]
        for m in snapshot["machines"]
     ],

     "Breakdowns":[
        m["breakdowns"]
        for m in snapshot["machines"]
     ]

     })

    fig = px.bar(

     break_df,

     x="Machine",

     y="Breakdowns",

     text="Breakdowns"

    )

    fig.update_traces(textposition="outside")

    st.plotly_chart(
     fig,
     use_container_width=True
    )

# ==========================================================
# LIVE MACHINE TABLE
# ==========================================================

    st.divider()

    st.header("📋 Live Machine Table")

    table = pd.DataFrame(snapshot["machines"])

    st.dataframe(

     table,

     use_container_width=True,

    hide_index=True

    )

# ==========================================================
# EVENT LOG
# ==========================================================

    st.divider()

    st.header("📜 Event Log")

    logs = []

    for operation in factory.operations:

     for machine in operation.machines:

        if hasattr(machine, "event_log"):

            logs.extend(machine.event_log)

    if len(logs):

     log_df = pd.DataFrame(logs)

     st.dataframe(

        log_df,

        use_container_width=True,

        hide_index=True

    )

    else:

     st.info("No events available.")

# ==========================================================
# PLAYBACK INFO
# ==========================================================

    st.divider()

    st.caption(

      f"Snapshot {st.session_state.snapshot_index+1} of {len(history)}"

    )

    st.progress(

     (st.session_state.snapshot_index+1)/len(history)

    )