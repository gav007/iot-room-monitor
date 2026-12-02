import socket
import ipaddress

RISKY_PORTS = {
    # Remote login / control
    21:    "FTP - file transfer, sends passwords in plain text",
    22:    "SSH - remote login (fine if passwords are strong)",
    23:    "Telnet - old remote login, no encryption, BAD",
    3389:  "RDP - Windows remote desktop, big attack target",
    5900:  "VNC - remote screen sharing, often weak passwords",
    5555:  "ADB - Android debug, full control of the device",

    # Web
    80:    "HTTP - web page, not encrypted",
    443:   "HTTPS - secure web page",
    8080:  "HTTP alt - often admin panels or test servers",
    8443:  "HTTPS alt - often device admin pages",
    5000:  "Flask / UPnP - dev web servers (your dashboard!)",

    # Email
    25:    "SMTP - sending mail, abused for spam",
    110:   "POP3 - old mail collection, plain text",
    143:   "IMAP - mail collection, plain text",

    # Windows file sharing
    135:   "Windows RPC - common worm target",
    139:   "NetBIOS - old Windows sharing",
    445:   "SMB - Windows file sharing, WannaCry used this",

    # Network services
    53:    "DNS - name lookups",
    161:   "SNMP - device monitoring, leaks info (UDP)",
    1900:  "UPnP - auto port opening, risky on routers (UDP)",
    7547:  "TR-069 - ISP router management, has been hacked",

    # Databases (should NEVER be open to a network)
    1433:  "MS SQL Server",
    3306:  "MySQL",
    5432:  "PostgreSQL",
    6379:  "Redis - often no password at all",
    27017: "MongoDB - often no password at all",

    # Smart home / IoT
    1883:  "MQTT - IoT messages, often no password",
    554:   "RTSP - camera video streams",
    8008:  "Chromecast",
    8009:  "Chromecast control",
    9100:  "Printer - raw printing",
    631:   "IPP - printer sharing",

    # Other
    24800: "Deskflow / Synergy - keyboard and mouse sharing",
    }

def port_scan(host):

    try:
        ipaddress.ip_address(host)
    except ValueError:
        return None

    open_ports = []

    for port in RISKY_PORTS:

        port_info = {}

        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        s.settimeout(0.3)

        result = s.connect_ex((host, port))

        if result == 0:
            
            service = RISKY_PORTS[port]
            
            
            
            print(f"Open {host} on port {port}")
            port_info["host"]=host
            port_info["port"]=port
            port_info["service"]=service
            open_ports.append(port_info)
        

        s.close()

    return open_ports