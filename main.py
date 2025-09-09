import asyncio
from bleak import BleakScanner
import pandas as pd
from datetime import datetime
import re

NAME_FILTER = "blueup"
OUTPUT_FILE = f"ble_scan_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

# Set the serial number range as integers
SERIAL_LOWER = 11000
SERIAL_UPPER = 11800

# Keep track of already seen MAC addresses globally
seen_macs = set()

def extract_valid_serials(name: str):
    """Extract serial numbers from device name within the range 011000-011800."""
    # Regex to find 6-digit numbers starting with '0' (leading zeros preserved)
    serial_candidates = re.findall(r"\b0*\d{6}\b", name)
    valid_serials = []
    for sn in serial_candidates:
        try:
            sn_int = int(sn)
            if SERIAL_LOWER <= sn_int <= SERIAL_UPPER:
                # Format serial number as zero-padded 6-digit string again
                valid_serials.append(f"{sn_int:06d}")
        except ValueError:
            continue
    return valid_serials

async def scan_ble_devices():
    print(f"Scanning for BLE devices named '{NAME_FILTER}' with serial numbers between 011000 and 011800...")
    devices = await BleakScanner.discover(timeout=30)
    print(f"Total devices found during scan: {len(devices)}")

    results = []
    for d in devices:
        name = d.name or ""
        name_lower = name.lower()

        if NAME_FILTER.lower() not in name_lower:
            continue

        # Skip duplicates by MAC address
        if d.address in seen_macs:
            continue

        valid_serials = extract_valid_serials(name)
        if not valid_serials:
            continue

        results.append({
            "Match": "YES",
            "Serial Number (if match)": ", ".join(valid_serials),
            "Name": name,
            "MAC Address": d.address,
            "RSSI (Signal Strength)": d.rssi,
            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

        seen_macs.add(d.address)

    # Sort so matched devices come first (all will be matched here)
    results.sort(key=lambda x: x["Match"] != "YES")
    return results

def save_to_excel(data):
    df = pd.DataFrame(data)
    df.to_excel(OUTPUT_FILE, index=False)
    print(f"✅ Scan complete. {len(df)} unique devices found matching '{NAME_FILTER}'.")
    print(f"✅ Results saved to {OUTPUT_FILE}")

async def main():
    all_results = []
    runs = 5 # Number of times to scan, you can change this

    for i in range(runs):
        print(f"\n--- Scan run {i+1} ---")
        devices = await scan_ble_devices()
        if devices:
            all_results.extend(devices)
            save_to_excel(all_results)
        else:
            print(f"⚠ No new devices found with name containing '{NAME_FILTER}'.")

if __name__ == "__main__":
    asyncio.run(main())
