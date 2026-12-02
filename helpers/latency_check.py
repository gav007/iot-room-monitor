def latency():
    import pexpect
    import re
    

    pattern = r"= ([\d.]+)/([\d.]+)/([\d.]+)/([\d.]+)"

    ping = pexpect.run("ping -c 10 -s 1000 8.8.8.8")
    output = ping.decode()
    time_ms = re.compile(pattern)
    match1 = re.search(time_ms, output)

    if match1 == None:
        return None
    

    return float(match1.group(2))

def latency_loop():
    import time
    from data.connect import save_reading
    while True:
        result = latency()
        if result != None:
            save_reading("latency", result)
        time.sleep(60)