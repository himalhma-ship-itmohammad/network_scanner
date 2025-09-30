#!/usr/bin/env python3
"""
🌐 ADVANCED NETWORK SCANNER & SECURITY ANALYZER
Developer: MOHAMMAD ALI
GitHub: himalhma-ship-timohammad
Description: Professional network analysis and security assessment tool
"""

import socket
import subprocess
import platform
import requests
import json
import os
import time
import threading
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

# =============================================
# 🎨 COLOR CLASS
# =============================================
class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    END = '\033[0m'

# =============================================
# 🎯 BANNER
# =============================================
def print_banner():
    os.system('clear' if os.name == 'posix' else 'cls')
    banner = f"""
{Colors.CYAN}{Colors.BOLD}
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║    ███    ██ ███████ ████████ ██     ██ ██ ███████ ██████      ║
║    ████   ██ ██         ██    ██     ██ ██ ██      ██   ██     ║
║    ██ ██  ██ █████      ██    ██  █  ██ ██ █████   ██████      ║
║    ██  ██ ██ ██         ██    ██ ███ ██ ██ ██      ██   ██     ║
║    ██   ████ ███████    ██     ███ ███  ██ ███████ ██   ██     ║
║                                                                ║
║               ADVANCED NETWORK SCANNER TOOL                   ║
║                   DEVELOPED BY: MOHAMMAD ALI                  ║
╚════════════════════════════════════════════════════════════════╝
{Colors.END}
"""
    print(banner)

# =============================================
# 🔍 NETWORK DISCOVERY
# =============================================
def get_network_info():
    print(f"{Colors.CYAN}{Colors.BOLD}🔍 NETWORK INFORMATION{Colors.END}")
    print(f"{Colors.WHITE}{'='*60}{Colors.END}")
    
    try:
        # Get hostname and local IP
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        
        print(f"🏠 Hostname: {Colors.GREEN}{hostname}{Colors.END}")
        print(f"📍 Local IP: {Colors.GREEN}{local_ip}{Colors.END}")
        
        # Get public IP
        try:
            public_ip = requests.get('https://api.ipify.org', timeout=5).text
            print(f"🌍 Public IP: {Colors.BLUE}{public_ip}{Colors.END}")
            
            # Get IP information
            ip_info = requests.get(f'http://ip-api.com/json/{public_ip}').json()
            if ip_info['status'] == 'success':
                print(f"🏢 ISP: {Colors.YELLOW}{ip_info.get('isp', 'Unknown')}{Colors.END}")
                print(f"🗺️ Location: {Colors.YELLOW}{ip_info.get('city', 'Unknown')}, {ip_info.get('country', 'Unknown')}{Colors.END}")
                
        except:
            print(f"{Colors.RED}❌ Could not fetch public IP information{Colors.END}")
            
    except Exception as e:
        print(f"{Colors.RED}❌ Error: {e}{Colors.END}")

# =============================================
# 📡 LIVE DEVICE DISCOVERY
# =============================================
def discover_live_devices():
    print(f"\n{Colors.CYAN}{Colors.BOLD}📡 DISCOVERING NETWORK DEVICES{Colors.END}")
    print(f"{Colors.WHITE}{'='*60}{Colors.END}")
    
    try:
        # Get local network range
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        network_prefix = '.'.join(local_ip.split('.')[:-1])
        
        print(f"🔎 Scanning network: {Colors.YELLOW}{network_prefix}.0/24{Colors.END}")
        print(f"{Colors.WHITE}This may take a few minutes...{Colors.END}")
        
        live_devices = []
        
        def ping_host(ip):
            try:
                param = '-n' if platform.system().lower() == 'windows' else '-c'
                command = ['ping', param, '1', '-W', '1', ip]
                result = subprocess.run(command, capture_output=True, text=True, timeout=2)
                
                if result.returncode == 0:
                    # Try to get hostname
                    try:
                        hostname = socket.gethostbyaddr(ip)[0]
                    except:
                        hostname = "Unknown"
                    
                    live_devices.append({
                        'ip': ip,
                        'hostname': hostname,
                        'status': 'Online'
                    })
                    print(f"✅ {Colors.GREEN}{ip} - {hostname}{Colors.END}")
            except:
                pass
        
        # Scan first 20 IPs for demo (you can increase)
        with ThreadPoolExecutor(max_workers=20) as executor:
            for i in range(1, 21):
                ip = f"{network_prefix}.{i}"
                executor.submit(ping_host, ip)
        
        print(f"\n📊 Found {Colors.GREEN}{len(live_devices)}{Colors.END} live devices")
        return live_devices
        
    except Exception as e:
        print(f"{Colors.RED}❌ Error: {e}{Colors.END}")
        return []

# =============================================
# 🔒 PORT SCANNER
# =============================================
def port_scan(target_ip, ports=None):
    if ports is None:
        ports = [21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 445, 993, 995, 1723, 3306, 3389, 5900, 8080]
    
    print(f"\n{Colors.CYAN}{Colors.BOLD}🔒 PORT SCAN: {target_ip}{Colors.END}")
    print(f"{Colors.WHITE}{'='*60}{Colors.END}")
    
    open_ports = []
    
    def scan_port(port):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((target_ip, port))
            sock.close()
            
            if result == 0:
                service_name = get_service_name(port)
                open_ports.append(port)
                print(f"🚨 {Colors.RED}Port {port}/TCP - OPEN - {service_name}{Colors.END}")
            else:
                print(f"✅ Port {port}/TCP - Closed")
                
        except:
            print(f"❌ Port {port}/TCP - Error")
    
    # Scan ports with threading
    with ThreadPoolExecutor(max_workers=10) as executor:
        executor.map(scan_port, ports)
    
    return open_ports

def get_service_name(port):
    services = {
        21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
        80: "HTTP", 110: "POP3", 135: "RPC", 139: "NetBIOS", 143: "IMAP",
        443: "HTTPS", 445: "SMB", 993: "IMAPS", 995: "POP3S", 1723: "PPTP",
        3306: "MySQL", 3389: "RDP", 5900: "VNC", 8080: "HTTP-Alt"
    }
    return services.get(port, "Unknown")

# =============================================
# 🌐 WEBSITE SECURITY SCANNER
# =============================================
def website_security_scan(url):
    print(f"\n{Colors.CYAN}{Colors.BOLD}🌐 WEBSITE SECURITY SCAN: {url}{Colors.END}")
    print(f"{Colors.WHITE}{'='*60}{Colors.END}")
    
    try:
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        response = requests.get(url, timeout=10, verify=False)
        
        security_checks = {
            'HTTPS Enabled': url.startswith('https://'),
            'Security Headers': check_security_headers(response.headers),
            'Server Info': response.headers.get('Server', 'Not disclosed'),
            'Content Type': response.headers.get('Content-Type', 'Not specified')
        }
        
        for check, result in security_checks.items():
            if result == True:
                print(f"✅ {Colors.GREEN}{check}: Yes{Colors.END}")
            elif result == False:
                print(f"❌ {Colors.RED}{check}: No{Colors.END}")
            else:
                print(f"🔍 {Colors.YELLOW}{check}: {result}{Colors.END}")
                
    except Exception as e:
        print(f"{Colors.RED}❌ Error scanning website: {e}{Colors.END}")

def check_security_headers(headers):
    important_headers = ['X-Frame-Options', 'X-Content-Type-Options', 
                        'Strict-Transport-Security', 'Content-Security-Policy']
    found = [h for h in important_headers if h in headers]
    return f"Found {len(found)}/{len(important_headers)} security headers"

# =============================================
# 📊 BANDWIDTH MONITOR
# =============================================
def bandwidth_monitor():
    print(f"\n{Colors.CYAN}{Colors.BOLD}📊 BANDWIDTH MONITOR{Colors.END}")
    print(f"{Colors.WHITE}{'='*60}{Colors.END}")
    
    try:
        # Network interface statistics (Linux/Android)
        if platform.system().lower() == 'linux':
            result = subprocess.run(['cat', '/proc/net/dev'], capture_output=True, text=True)
            print("📈 Network Interface Statistics:")
            print(result.stdout[:500])  # Show first 500 chars
            
        print(f"\n{Colors.YELLOW}💡 Tip: Use tools like 'nethogs' or 'iftop' for detailed monitoring{Colors.END}")
        
    except Exception as e:
        print(f"{Colors.RED}❌ Error: {e}{Colors.END}")

# =============================================
# 📝 REPORT GENERATOR
# =============================================
def generate_network_report(devices, open_ports, scan_time):
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"network_scan_report_{timestamp}.txt"
    
    report = f"""
NETWORK SECURITY SCAN REPORT
Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Developer: MOHAMMAD ALI
Tool: Advanced Network Scanner

SCAN SUMMARY:
- Scan Duration: {scan_time} seconds
- Live Devices Found: {len(devices)}
- Open Ports Found: {len(open_ports)}

LIVE DEVICES:
{json.dumps(devices, indent=2)}

OPEN PORTS:
{open_ports}

SECURITY RECOMMENDATIONS:
1. Close unused ports on devices
2. Use strong passwords for all services
3. Enable firewall protection
4. Regular security updates
5. Monitor network traffic

NOTE: This tool is for educational and authorized testing only.
Unauthorized network scanning may be illegal.

Stay Secure! 🔒
"""
    
    with open(filename, 'w') as f:
        f.write(report)
    
    print(f"\n{Colors.GREEN}💾 Full report saved: {Colors.BOLD}{filename}{Colors.END}")

# =============================================
# 🎯 MAIN MENU
# =============================================
def main_menu():
    print(f"{Colors.YELLOW}{Colors.BOLD}🎯 NETWORK SCANNER OPTIONS:{Colors.END}")
    print(f"{Colors.WHITE}1. 🔍 Network Information")
    print(f"2. 📡 Discover Live Devices")
    print(f"3. 🔒 Port Scanner")
    print(f"4. 🌐 Website Security Scan")
    print(f"5. 📊 Bandwidth Monitor")
    print(f"6. 🚀 Complete Network Audit")
    print(f"7. 🚪 Exit{Colors.END}")
    
    return input(f"\n{Colors.CYAN}👉 Choose option (1-7): {Colors.END}").strip()

# =============================================
# 🚀 MAIN APPLICATION
# =============================================
def main():
    start_time = time.time()
    
    try:
        while True:
            print_banner()
            choice = main_menu()
            
            if choice == '1':
                get_network_info()
                
            elif choice == '2':
                devices = discover_live_devices()
                
            elif choice == '3':
                target = input(f"{Colors.CYAN}Enter target IP: {Colors.END}").strip()
                if target:
                    open_ports = port_scan(target)
                else:
                    print(f"{Colors.RED}❌ Please enter a valid IP address{Colors.END}")
                    
            elif choice == '4':
                url = input(f"{Colors.CYAN}Enter website URL: {Colors.END}").strip()
                if url:
                    website_security_scan(url)
                else:
                    print(f"{Colors.RED}❌ Please enter a valid URL{Colors.END}")
                    
            elif choice == '5':
                bandwidth_monitor()
                
            elif choice == '6':
                print(f"\n{Colors.PURPLE}🚀 STARTING COMPLETE NETWORK AUDIT...{Colors.END}")
                get_network_info()
                devices = discover_live_devices()
                
                if devices:
                    target_ip = input(f"{Colors.CYAN}Enter target IP for port scan: {Colors.END}").strip()
                    if target_ip:
                        open_ports = port_scan(target_ip)
                
                url = input(f"{Colors.CYAN}Enter website for security scan: {Colors.END}").strip()
                if url:
                    website_security_scan(url)
                
                scan_time = round(time.time() - start_time, 2)
                generate_network_report(devices if 'devices' in locals() else [], 
                                      open_ports if 'open_ports' in locals() else [], 
                                      scan_time)
                
            elif choice == '7':
                print(f"\n{Colors.GREEN}👋 Thank you for using Advanced Network Scanner!{Colors.END}")
                break
                
            else:
                print(f"{Colors.RED}❌ Invalid choice! Please try again.{Colors.END}")
            
            input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.END}")
                
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}⚠️ Scan interrupted by user{Colors.END}")
    except Exception as e:
        print(f"\n{Colors.RED}❌ Unexpected error: {e}{Colors.END}")

# =============================================
# 🚀 START THE APPLICATION
# =============================================
if __name__ == "__main__":
    main()
