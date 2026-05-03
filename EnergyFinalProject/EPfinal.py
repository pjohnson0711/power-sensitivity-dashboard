#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Apr 28 14:32:06 2026

@author: pbelli
"""


import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(layout="wide")
st.title("Hyperion Project Power Option Sensitivity Dashboard")

KG_TO_GAL = 0.264172

# =====================================================
# SIDEBAR INPUTS
# =====================================================

st.sidebar.header("Shared Inputs")

W_target = st.sidebar.slider(
    "Target Net Power (MW)",
    500,1000,750,
    key="power"
)

hfg = st.sidebar.slider(
    "Latent Heat h_fg (kJ/kg)",
    2200,2500,2400,
    key="hfg"
)

cycles = st.sidebar.slider(
    "Cycles of Concentration - Cooling Tower Blowdown",
    3,8,5,
    key="cycles"
)


# ---------------- NGCC ----------------

st.sidebar.header("NGCC Inputs")

T_iso = 288.0

T_la = st.sidebar.slider(
    "Ambient Temperature (K)",
    290.0,320.0,305.0,
    key="temp"
)

K_eta = st.sidebar.slider(
    "NGCC Temp Coefficient",
    0.0010,0.0020,0.0015,
    key="keta"
)

rp = st.sidebar.slider(
    "Pressure Ratio",
    18.0,22.0,20.0,
    key="rp"
)

eta_c = st.sidebar.slider(
    "Compressor Efficiency",
    0.75,0.95,0.85,
    key="etac"
)

eta_t = st.sidebar.slider(
    "Turbine Efficiency",
    0.80,0.95,0.90,
    key="etat"
)

T4 = st.sidebar.slider(
    "Turbine Exhaust T4 (K)",
    800,950,873,
    key="t4"
)

eta_iso=0.60
gamma=1.4
LHV=47610
cp=1.1


# ---------------- Nuclear ----------------

st.sidebar.header("Nuclear Inputs")

eta_nuc = st.sidebar.slider(
    "Traditional Nuclear Efficiency",
    0.30,0.38,0.33,
    key="etanuc"
)

st.sidebar.header("NuScale SMR Inputs")
modules = st.sidebar.slider(
    "SMR Modules",
    8,15,10,
    key="modules"
)


# =====================================================
# TABS
# =====================================================

tab1,tab2,tab3,tab4 = st.tabs([
"Natural Gas",
"Traditional Nuclear",
"NuScale SMR",
"Comparison Dashboard"
])

# =====================================================
# TAB 1 NGCC
# =====================================================

with tab1:

    st.header("Natural Gas Combined Cycle")

    eta_la = eta_iso*(1-K_eta*(T_la-T_iso))

    Qin = W_target/eta_la
    Qrej = Qin-W_target

    T2s=T_la*(rp**((gamma-1)/gamma))
    T2=T_la+(T2s-T_la)/eta_c

    P3=rp*0.99
    term=(1/P3)**((gamma-1)/gamma)

    T3=T4/(1-eta_t*(1-term))

    mfuel=(Qin*1e6)/(LHV*1000)

    mair=mfuel*LHV/(cp*(T3-T2))

    AFR=mair/mfuel

    co2 = mfuel*3600*24*365*(44/16)*3/1000

    mdot=(Qrej*1e6)/(hfg*1000)

    annual_water=mdot*3600*24*365

    makeup=annual_water*(1+1/(cycles-1))

    c1,c2=st.columns(2)

    with c1:
        st.metric("Efficiency",f"{eta_la*100:.2f}%")
        st.metric("Thermal Input",f"{Qin:.0f} MW")
        st.metric("Waste Heat",f"{Qrej:.0f} MW")
        st.metric("Fuel Flow",f"{mfuel:.1f} kg/s")
        st.metric("Air Fuel Ratio",f"{AFR:.1f}:1")

    with c2:
        st.metric("Annual Water",f"{annual_water:.2e} kg/yr")
        st.metric("Makeup + Blowdown",f"{makeup:.2e} kg/yr")
        st.metric("CO₂ (3 plants)",f"{co2:.2e} metric tons/yr")


# =====================================================
# TAB 2 TRADITIONAL NUCLEAR
# =====================================================

with tab2:

    st.header("Traditional Nuclear")

    Qin_nuc=W_target/eta_nuc
    Qrej_nuc=Qin_nuc-W_target

    mdot_nuc=(Qrej_nuc*1e6)/(hfg*1000)

    annual_nuc=mdot_nuc*3600*24*365

    makeup_nuc=annual_nuc*(1+1/(cycles-1))

    cfs_nuc=(mdot_nuc/1000)*35.3

    st.metric("Thermal Input",f"{Qin_nuc:.0f} MW")
    st.metric("Waste Heat",f"{Qrej_nuc:.0f} MW")
    st.metric("Evap Makeup",f"{mdot_nuc:.0f} kg/s")
    st.metric("Cooling Flow",f"{cfs_nuc:.1f} CFS")
    st.metric("Annual Water",f"{annual_nuc:.2e} kg/yr")
    st.metric("Total Makeup",f"{makeup_nuc:.2e} kg/yr")


# =====================================================
# TAB 3 NUSCALE
# =====================================================

with tab3:

    st.header('NuScale Small Modular Reactor')

    # -------------------------
    # Constants
    # -------------------------

    module_power = 77        # MW/module
    eta_base = 0.308
    k = 0.005   # efficiency gain per added module

    # -------------------------
    # Required modules to meet demand
    # -------------------------

    modules_required = int(np.ceil(W_target / module_power))

    # Optional: user-selected modules (for comparison)
    modules_selected = modules

    # -------------------------
    # Efficiency scaling
    # -------------------------

    eta_required = eta_base * (1 + k*(modules_required - 1))
    eta_selected = eta_base * (1 + k*(modules_selected - 1))

    # -------------------------
    # Power output
    # -------------------------

    W_required = modules_required * module_power
    W_selected = modules_selected * module_power

    # -------------------------
    # Thermal input
    # -------------------------

    Qin_required = W_required / eta_required
    Qrej_required = Qin_required - W_required

    Qin_selected = W_selected / eta_selected
    Qrej_selected = Qin_selected - W_selected

    # -------------------------
    # Cooling
    # -------------------------

    mdot_required = (Qrej_required*1e6)/(hfg*1000)
    annual_required = mdot_required*3600*24*365
    makeup_required = annual_required*(1+1/(cycles-1))

    mdot_selected = (Qrej_selected*1e6)/(hfg*1000)
    annual_selected = mdot_selected*3600*24*365
    makeup_selected = annual_selected*(1+1/(cycles-1))

    # -------------------------
    # Capacity gap insight
    # -------------------------

    capacity_gap = W_selected - W_target

    # -------------------------
    # Display
    # -------------------------

    st.subheader('System Sized to Meet Demand')

    c1, c2 = st.columns(2)

    with c1:
        st.metric('Modules Required', modules_required)
        st.metric('Actual Output', f'{W_required:.0f} MW')
        st.metric('Efficiency', f'{eta_required*100:.2f}%')
        st.metric('Thermal Input', f'{Qin_required:.0f} MW')

    with c2:
        st.metric('Waste Heat', f'{Qrej_required:.0f} MW')
        st.metric('Annual Water', f'{annual_required:.2e} kg/yr')
        st.metric('Total Makeup', f'{makeup_required:.2e} kg/yr')

    # -------------------------
    # Optional comparison section
    # -------------------------

    st.subheader('User-Selected Design (Optional Comparison)')

    c3, c4 = st.columns(2)

    with c3:
        st.metric('Selected Modules', modules_selected)
        st.metric('Power Output', f'{W_selected:.0f} MW')
        st.metric('Efficiency', f'{eta_selected*100:.2f}%')
        st.metric('Capacity Difference', f'{capacity_gap:.0f} MW')

    with c4:
        st.metric('Waste Heat', f'{Qrej_selected:.0f} MW')
        st.metric('Annual Water', f'{annual_selected:.2e} kg/yr')
        st.metric('Total Makeup', f'{makeup_selected:.2e} kg/yr')

# =====================================================
# TAB 4 COMPARISON + MONTE CARLO
# =====================================================

with tab4:

    st.header('Scaling Comparison Dashboard')

    # ---------------------------------
    # Global styling (paper quality)
    # ---------------------------------
    plt.rcParams.update({
        "font.size": 11,
        "axes.labelsize": 11,
        "axes.titlesize": 12
    })

    # Sweep plant size
    load = np.linspace(300,1500,60)

    # =================================
    # NGCC scaling
    # =================================
    eta_ng = eta_la
    Qin_ng = load / eta_ng
    Qrej_ng = Qin_ng - load

    water_ng = ((Qrej_ng*1e6)/(hfg*1000))*3600*24*365 * KG_TO_GAL

    mfuel_ng = (Qin_ng*1e6)/(LHV*1000)
    co2_ng = mfuel_ng*3600*24*365*(44/16)/1000


    # =================================
    # Nuclear scaling
    # =================================
    Qin_n = load / eta_nuc
    Qrej_n = Qin_n - load

    water_n = ((Qrej_n*1e6)/(hfg*1000))*3600*24*365 * KG_TO_GAL


    # =================================
    # SMR scaling
    # =================================
    module_power = 77
    eta_base = 0.308
    k = 0.005

    modules_sweep = np.ceil(load / module_power)
    eta_smr_sweep = eta_base * (1 + k*(modules_sweep - 1))

    W_smr_sweep = modules_sweep * module_power

    Qin_s = W_smr_sweep / eta_smr_sweep
    Qrej_s = Qin_s - W_smr_sweep

    water_s = ((Qrej_s*1e6)/(hfg*1000))*3600*24*365 * KG_TO_GAL


    # =================================
    # 📊 ROW 1
    # =================================
    col1, col2 = st.columns(2)

    with col1:
        fig1, ax1 = plt.subplots(figsize=(6,4))

        ax1.plot(load, co2_ng/1e6, label='NGCC')
        ax1.plot(load, np.zeros_like(load), '--', label='Nuclear / SMR')

        ax1.set_title('CO₂ Emissions vs Plant Size')
        ax1.set_xlabel('Net Capacity (MW)')
        ax1.set_ylabel('CO₂ Emissions (Mt/year)')
        ax1.set_xlim(300,1500)
        ax1.legend()
        ax1.grid(True)

        st.pyplot(fig1, use_container_width=True)

    with col2:
        fig2, ax2 = plt.subplots(figsize=(6,4))

        ax2.plot(load, water_ng/1e9, label='NGCC')
        ax2.plot(load, water_n/1e9, label='Traditional Nuclear')
        ax2.plot(load, water_s/1e9, label='NuScale SMR')

        ax2.set_title('Cooling Water Use vs Plant Size')
        ax2.set_xlabel('Net Capacity (MW)')
        ax2.set_ylabel('Water Use (billion gal/year)')
        ax2.set_xlim(300,1500)
        ax2.legend()
        ax2.grid(True)

        st.pyplot(fig2, use_container_width=True)


    # =================================
    # 📊 ROW 2
    # =================================
    col3, col4 = st.columns(2)

    with col3:
        fig3, ax3 = plt.subplots(figsize=(6,4))

        ax3.plot(load, Qrej_ng, label='NGCC')
        ax3.plot(load, Qrej_n, label='Traditional Nuclear')
        ax3.plot(load, Qrej_s, label='NuScale SMR')

        ax3.set_title('Waste Heat Rejection vs Plant Size')
        ax3.set_xlabel('Net Capacity (MW)')
        ax3.set_ylabel('Rejected Heat (MW)')
        ax3.set_xlim(300,1500)
        ax3.legend()
        ax3.grid(True)

        st.pyplot(fig3, use_container_width=True)

    with col4:
        fig4, ax4 = plt.subplots(figsize=(6,4))

        ax4.plot(load, modules_sweep, marker='o')

        ax4.set_title('SMR Module Requirement vs Load')
        ax4.set_xlabel('Required Load (MW)')
        ax4.set_ylabel('Modules Required')
        ax4.set_xlim(300,1500)
        ax4.grid(True)

        # 🔥 Annotation (key insight)
        ax4.annotate(
            'Step increase due to\nmodule addition',
            xy=(800, np.ceil(800/77)),
            xytext=(950, np.ceil(800/77)+2),
            arrowprops=dict(arrowstyle='->')
        )

        st.pyplot(fig4, use_container_width=True)


    # =================================
    # 📊 NEW: Sensitivity Plot
    # =================================
    st.subheader("NGCC Temperature Sensitivity")

    temps = np.linspace(290,320,40)
    eta_temp = eta_iso*(1-K_eta*(temps-T_iso))

    fig5, ax5 = plt.subplots(figsize=(6,4))
    ax5.plot(temps, eta_temp*100)

    ax5.set_title('NGCC Efficiency vs Ambient Temperature')
    ax5.set_xlabel('Temperature (K)')
    ax5.set_ylabel('Efficiency (%)')
    ax5.grid(True)

    st.pyplot(fig5)


    # =================================
    # SMR at target load (for table)
    # =================================
    modules_required = int(np.ceil(W_target / module_power))

    eta_required = eta_base * (1 + k*(modules_required - 1))
    W_required = modules_required * module_power

    Qin_required = W_required / eta_required
    Qrej_required = Qin_required - W_required

    mdot_required = (Qrej_required*1e6)/(hfg*1000)
    annual_smr = mdot_required*3600*24*365 * KG_TO_GAL


    # =================================
    # 📊 Normalized metrics
    # =================================
    st.subheader('Normalized Performance Metrics')

    norm = pd.DataFrame({

        'Technology': ['NGCC','Traditional Nuclear','NuScale SMR'],

        'CO₂ (ton/MWh)': [
            co2/(W_target*8760),
            0,
            0
        ],

        'Heat Rejected (MWh/MWh)': [
            Qrej/W_target,
            Qrej_nuc/W_target,
            Qrej_required/W_target
        ],

        'Water (gal/MWh)': [
            annual_water*KG_TO_GAL/(W_target*8760),
            annual_nuc*KG_TO_GAL/(W_target*8760),
            annual_smr/(W_target*8760)
        ]

    })

    st.dataframe(norm)