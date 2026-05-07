"""Streamlit dashboard showing live/updating simulation results."""
import streamlit as st
import pandas as pd
import plotly.express as px
import os
import sys

# add project root to path so imports work
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from simulation.runner import run_simulation
import numpy as np


st.set_page_config(page_title="Hydrogen Twin Dashboard", layout="wide")

st.title("Hydrogen 4.0 — Digital Twin Dashboard")

DATA_PATH = "outputs/simulation_output.csv"

# load existing calibration results (if any)
calib_path = "outputs/calibration_results.csv"
best_calib = None
if os.path.exists(calib_path):
    try:
        _cdf = pd.read_csv(calib_path)
        if not _cdf.empty:
            r = _cdf.loc[_cdf['rmse'].idxmin()]
            best_calib = {"faradaic_eff": float(r['faradaic_eff']), "compressor_kwh_per_kg": float(r['compressor_kwh_per_kg'])}
    except Exception:
        best_calib = None

with st.sidebar:
    st.header("Simulation Controls")
    voltage_v = st.number_input("Stack voltage (V)", value=1.8, step=0.01)
    default_fe = best_calib['faradaic_eff'] if best_calib else 0.95
    faradaic_eff = st.slider("Faradaic efficiency", 0.7, 0.99, float(default_fe))
    installed_power = st.number_input("Electrolyzer installed power (kW)", value=50.0)
    default_comp = best_calib['compressor_kwh_per_kg'] if best_calib else 0.5
    compressor_kwh_per_kg = st.number_input("Compressor kWh/kg", value=float(default_comp))
    fuelcell_eff = st.slider("Fuel cell efficiency", 0.2, 0.8, 0.5)
    hours = st.number_input("Simulation hours", value=24, min_value=1, max_value=168)
    if st.button("Run simulation"):
        df = run_simulation(hours=hours, electrolyzer_voltage=voltage_v,
                            faradaic_eff=faradaic_eff, installed_power_kw=installed_power,
                            compressor_kwh_per_kg=compressor_kwh_per_kg, fuelcell_eff=fuelcell_eff)
        os.makedirs("outputs", exist_ok=True)
        df.to_csv(DATA_PATH)
        st.success("Simulation complete and saved to outputs/simulation_output.csv")
    if best_calib:
        if st.button("Run simulation with calibrated params"):
            df = run_simulation(hours=hours, electrolyzer_voltage=voltage_v,
                                faradaic_eff=best_calib['faradaic_eff'], installed_power_kw=installed_power,
                                compressor_kwh_per_kg=best_calib['compressor_kwh_per_kg'], fuelcell_eff=fuelcell_eff)
            os.makedirs("outputs", exist_ok=True)
            df.to_csv("outputs/simulation_calibrated.csv")
            st.success("Calibrated simulation saved to outputs/simulation_calibrated.csv")
    st.markdown("---")
    st.header("Calibration")
    ref_file = st.file_uploader("Upload UniSim reference CSV for calibration (must contain h2_produced_kg)", type=["csv"]) 
    if ref_file is not None:
        try:
            ref_df = pd.read_csv(ref_file, parse_dates=True, index_col=0)
            st.write("Reference preview:")
            st.dataframe(ref_df.head())
            if st.button("Calibrate model to reference"):
                from simulation.calibration import grid_search_fit
                with st.spinner("Running calibration (grid search)... this may take a moment"):
                    best, results = grid_search_fit(ref_df, start=ref_df.index[0].strftime('%Y-%m-%d'), hours=len(ref_df),
                                                    voltage_v=voltage_v, faradaic_range=(0.8, 0.99), compressor_range=(0.05, 1.0), steps=12)
                st.success(f"Best params: faradaic_eff={best['faradaic_eff']:.3f}, compressor_kwh_per_kg={best['compressor_kwh_per_kg']:.3f}, rmse={best['rmse']:.5f}")
                st.download_button("Download calibration results (CSV)", results.to_csv(index=False), file_name="calibration_results.csv")
            # validation against model output
            sim_path = "outputs/simulation_calibrated.csv" if os.path.exists("outputs/simulation_calibrated.csv") else DATA_PATH
            if os.path.exists(sim_path):
                try:
                    sim_df = pd.read_csv(sim_path, index_col=0, parse_dates=True)
                    n = min(len(ref_df), len(sim_df))
                    if 'h2_produced_kg' in ref_df.columns and 'h2_produced_kg' in sim_df.columns:
                        ref_vals = ref_df['h2_produced_kg'].values[:n]
                        sim_vals = sim_df['h2_produced_kg'].values[:n]
                        mae = np.mean(np.abs(ref_vals - sim_vals))
                        rmse = np.sqrt(np.mean((ref_vals - sim_vals)**2))
                        st.markdown("**Validation metrics (H2 produced):**")
                        st.write({"MAE": float(mae), "RMSE": float(rmse)})
                        fig_cmp = px.line(x=range(n), y=[ref_vals, sim_vals], labels={"x":"t","y":"H2 kg"},
                                          title="Reference vs Model H2 production (first n points)")
                        fig_cmp.data[0].name = 'reference'
                        fig_cmp.data[1].name = 'model'
                        st.plotly_chart(fig_cmp, width='stretch')
                except Exception:
                    pass
        except Exception as e:
            st.error(f"Failed to read reference CSV: {e}")

col1, col2 = st.columns([2, 1])

with col1:
    st.header("Time Series Charts")
    if os.path.exists(DATA_PATH):
        df = pd.read_csv(DATA_PATH, index_col=0, parse_dates=True)
        fig1 = px.line(df, y=["solar_power_kw"], title="Solar Power (kW)")
        fig2 = px.line(df, y=["h2_produced_kg", "h2_used_kg"], title="Hydrogen Production / Use (kg)")
        fig3 = px.line(df, y=["storage_kg"], title="Storage Level (kg)")
        fig4 = px.line(df, y=["fuelcell_power_kw", "demand_kw"], title="Power: Fuel Cell vs Demand (kW)")

        st.plotly_chart(fig1, width='stretch')
        st.plotly_chart(fig2, width='stretch')
        st.plotly_chart(fig3, width='stretch')
        st.plotly_chart(fig4, width='stretch')
    else:
        st.info("Run the simulation using controls on the left or `python main.py --simulate`.")

with col2:
    st.header("Live Metrics")
    if os.path.exists(DATA_PATH):
        last = df.iloc[-1]
        st.metric("Solar Power (kW)", f"{last.solar_power_kw:.2f}")
        st.metric("H2 Production (kg/hr)", f"{last.h2_produced_kg:.3f}")
        st.metric("Storage (kg)", f"{last.storage_kg:.2f}")
        st.metric("Fuel Cell Power (kW)", f"{last.fuelcell_power_kw:.2f}")

    st.markdown("---")
    st.markdown("**Usage:** change parameters and press **Run simulation** to regenerate outputs and charts.")
