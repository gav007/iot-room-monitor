#! /usr/bin/env python3
import pexpect
import re
import sys

pattern = r"time=(\d+\.\d)"
total_time = 0

ping = pexpect.run("ping -c 10 -s 1000 8.8.8.8")
output = ping.decode()
time_ms = re.compile(pattern)
match1 = re.findall(time_ms, output)

if len(match1) != 10:
    print("10 readings not captured", file=sys.stderr)
    sys.exit(1)
else:
    for time in match1:
        time = float(time)
        total_time += time
    
    average_time = total_time / len(match1)

print(average_time)
print(output)
