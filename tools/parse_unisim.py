"""Extract readable strings from a UniSim .usc binary file and search for numeric parameters.

Usage:
  python tools/parse_unisim.py path/to/electrolyzer.usc

The script prints found printable strings and attempts to locate common parameter keywords.
"""
import sys
import re


def extract_strings(path, min_len=4):
    out = []
    with open(path, 'rb') as f:
        data = f.read()
    cur = []
    for b in data:
        if 32 <= b <= 126:
            cur.append(chr(b))
        else:
            if len(cur) >= min_len:
                out.append(''.join(cur))
            cur = []
    if len(cur) >= min_len:
        out.append(''.join(cur))
    return out


def search_parameters(strings):
    text = '\n'.join(strings)
    patterns = {
        'energy_kwh_per_kg': r"(kW?h/kg|kW?h\s*/\s*kg|kWh/kg)[:=\s]*([0-9]+\.?[0-9]*)",
        'voltage': r"(V|Voltage)[:=\s]*([0-9]+\.?[0-9]*)",
        'current': r"(A|Current)[:=\s]*([0-9]+\.?[0-9]*)",
        'efficiency': r"(efficiency|Eff)[:=\s]*([0-9]+\.?[0-9]*)",
    }
    found = {}
    for k, p in patterns.items():
        m = re.search(p, text, flags=re.IGNORECASE)
        if m:
            found[k] = m.groups()
    return found


def main():
    if len(sys.argv) < 2:
        print('Usage: python tools/parse_unisim.py path/to/file.usc')
        return
    path = sys.argv[1]
    print('Extracting printable strings from', path)
    strings = extract_strings(path)
    print(f'Found {len(strings)} candidate strings. Showing first 200:')
    for s in strings[:200]:
        print(s)

    print('\nAttempting to search for numeric parameters...')
    params = search_parameters(strings)
    if params:
        print('Found parameters:')
        for k, v in params.items():
            print(k, v)
    else:
        print('No parameter matches found. Consider opening the UniSim case and exporting CSV or PDF.')


if __name__ == '__main__':
    main()
