from helpers.latency_check import latency
from data.connect import save_reading
import time

while True:
    result = latency()
    if result != None:
        save_reading("latency", result)
        print("Saved latency", result)

    time.sleep(60)

