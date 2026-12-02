import subprocess

def wifi_scan():

    # COMMAND
    try:
        result = subprocess.run(
            ["nmcli", "-t", "-f", "SSID,SIGNAL,CHAN,SECURITY,IN-USE,FREQ", "dev", "wifi", "list","--rescan", "no", "ifname", "wlan1"],
            capture_output=True,
            timeout=10,   
            text=True              
        )

         # CHOPS EACH LINE INTO A LIST
        lines = result.stdout.strip().splitlines()
    
        networks = []
    
    
        for line in lines:
    
            # IF LINE IS EMPTY SKIP
            if line == "":
                continue
    
            # SPLITS EACH LINE BY COLON
            parts = line.split(":")
    
            # NETWORK DICT
            network = {}
    
            # VARS
            SSID = parts[0]
            SIGNAL = int(parts[1])
            CHANNEL = int(parts[2])
            SECURITY = parts[3]
            CONNECTED = parts[4]
            FREQ_RAW = parts[5]
    
            # CREATE A DICT
            if SSID == "":
                network["SSID"]="HIDDEN"
            else:
                network["SSID"]=SSID
            
            network["SIGNAL"]=SIGNAL
            network["CHANNEL"]=CHANNEL
            network["SECURITY"]=SECURITY
            
            if CONNECTED == "*":
                network["CONNECTED"]=True
            else:
                network["CONNECTED"]=False

            FREQ_SPLIT = FREQ_RAW.split()
            FREQ = int(FREQ_SPLIT.pop(0))

            network["FREQ"]=FREQ
            network["DISTANCE"]=estimate_distance(network["SIGNAL"], network["FREQ"])

            # APPEND DICT TO LIST
            networks.append(network)
    
        
        return networks, ""

    
    except subprocess.TimeoutExpired:
        print("Process Timed out, please try again")
        return [], "Process Timed out, please try again"
    
    
   
def estimate_distance(signal, freq):

    # PERCENT TO DBM
    dbm = -40 - (100 - signal) *0.6
    
    if freq < 3000:
        x = -40
    else:
        x = -47

    # DISTANCE
    distance = 10**((x - dbm)/(10*3.5))

    return round(distance,1)




