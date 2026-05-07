"""Main runner for the digital twin simulation and optional MQTT publishing."""
import argparse
from simulation.runner import run_simulation
import pandas as pd
import os


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--simulate", action="store_true", help="Run simulation and save outputs")
    parser.add_argument("--publish", action="store_true", help="Publish simulation to MQTT broker localhost")
    args = parser.parse_args()

    os.makedirs("outputs", exist_ok=True)

    if args.simulate:
        df = run_simulation()
        out = "outputs/simulation_output.csv"
        df.to_csv(out, index=True)
        print(f"Saved simulation to {out}")

    if args.publish:
        # import paho mqtt publisher lazily to avoid requiring it for simple simulation
        try:
            from mqtt.publisher import MQTTPublisher
        except Exception as e:
            print("Cannot import MQTT publisher:", e)
            return

        df = pd.read_csv("outputs/simulation_output.csv", index_col=0, parse_dates=True)
        pub = MQTTPublisher(broker="localhost", port=1883)
        for ts, row in df.iterrows():
            payload = {
                "time": ts.isoformat(),
                "solar_power_kW": float(row.solar_power_kw),
                "h2_prod_kg": float(row.h2_produced_kg),
                "storage_kg": float(row.storage_kg),
                "fuelcell_power_kW": float(row.fuelcell_power_kw),
            }
            pub.publish("hydrogen/solar", payload)


if __name__ == "__main__":
    main()
