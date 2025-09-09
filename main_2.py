import subprocess
import re

def get_gateway_mac(ip="192.168.4.1"):
    # 1. Ping the gateway
    try:
        subprocess.run(["ping", "-n", "1", ip], capture_output=True, text=True, check=True)
    except subprocess.CalledProcessError:
        print(f"❌ Cannot reach {ip}")
        return None

    # 2. Check ARP table for MAC address
    arp_result = subprocess.run(["arp", "-a", ip], capture_output=True, text=True)
    mac_match = re.search(r"([0-9a-f]{2}(-[0-9a-f]{2}){5})", arp_result.stdout.lower())
    if mac_match:
        return mac_match.group(1).replace("-", ":")
    else:
        print(f"❌ No MAC found for {ip}")
        return None

if __name__ == "__main__":
    gateway_mac = get_gateway_mac()
    if gateway_mac:
        print(f"Gateway MAC Address: {gateway_mac}")
        # For AP MAC — we need to know if it’s available via HTTP or another interface
