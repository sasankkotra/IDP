# Digital Twin and Smart Energy Management for Hydrogen 4.0

Overview
- Prototype digital twin for a solar-to-hydrogen system including electrolyzer, storage, and fuel cell.

Quick setup
1. Create and activate a Python 3.11+ virtual environment.
2. Install dependencies:

   pip install -r requirements.txt

Running the prototype

- Run the simulation and publisher (writes outputs/ and can publish to MQTT):

  python main.py --simulate

- Run the Streamlit dashboard:

  streamlit run dashboard/streamlit_app.py

Tools: automatic parameter extraction
- `tools/parse_pdf.py`: extract text from a PDF and search for likely electrolyzer parameters (requires `pdfminer.six`).
- `tools/parse_unisim.py`: extract printable strings from a UniSim `.usc` binary and search for numeric patterns.

Run after you upload `Electrolyzer.pdf` and/or `electrolyzer.usc` to the project folder:

```
pip install pdfminer.six
python tools/parse_pdf.py Electrolyzer.pdf
python tools/parse_unisim.py electrolyzer.usc
```

If the automatic extraction finds parameters I will use them to implement a Faraday-based electrolyzer model and calibrate the dashboard.

Project layout

project_root/
- data/: sample datasets
- mqtt/: publisher and subscriber scripts
- dashboard/: Streamlit app
- simulation/: model implementations
- models/: storage and fuel cell models
- utils/: helpers and manager
- outputs/: generated CSV outputs
- main.py
- requirements.txt
- README.md
