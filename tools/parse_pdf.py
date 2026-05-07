"""Extract text from a PDF and search for electrolyzer parameters.

Requires: pip install pdfminer.six

Usage:
  python tools/parse_pdf.py path/to/Electrolyzer.pdf
"""
import sys
import re
from io import StringIO
from pdfminer.high_level import extract_text


def search_parameters(text):
    patterns = {
        'kwh_per_kg': r"(kWh/kg|kW?h/kg)[\s:=]*([0-9]+\.?[0-9]*)",
        'faradaic_eff': r"(Faradaic efficiency|Faraday)[\s:=]*([0-9]+\.?[0-9]*)",
        'voltage': r"(Voltage|V)[:=\s]*([0-9]+\.?[0-9]*)",
        'current': r"(Current|A)[:=\s]*([0-9]+\.?[0-9]*)",
        'production_rate': r"(kg/h|kg/hr|kg per hour)[:=\s]*([0-9]+\.?[0-9]*)",
    }
    found = {}
    for k, p in patterns.items():
        m = re.search(p, text, flags=re.IGNORECASE)
        if m:
            found[k] = m.groups()
    return found


def main():
    if len(sys.argv) < 2:
        print('Usage: python tools/parse_pdf.py path/to/Electrolyzer.pdf')
        return
    path = sys.argv[1]
    print('Extracting text from', path)
    text = extract_text(path)
    print('Document length (chars):', len(text))

    params = search_parameters(text)
    if params:
        print('Found parameters:')
        for k, v in params.items():
            print(k, v)
    else:
        print('No parameter matches found. You may need to provide clearer CSV/exported tables from UniSim.')


if __name__ == '__main__':
    main()
