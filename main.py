
# IMPORT HELPERS

from helpers.stream_data import get_data, open_port
from helpers.convert import raw_to_celsius
from helpers.smooth_data_variance import smooth_data
from data.connect import save_reading
from helpers.temp_last_hour import temp_hour
import threading, time
from helpers.latency_check import latency
from helpers.latency_check import latency_loop
from helpers.fan import control
from helpers.fan_mode import get_mode, set_mode
from helpers.clean_reading import check_reading

# RUN MAIN

def main():
    FAN = 0
    
    # THREAD TO RUN PINGS TEST

    threading.Thread(target=latency_loop, daemon=True).start()

    # CONNECT BLUETOOTH

    arduino_port = open_port()

    # ADD TEMP READING TO THE LIST TO BE PROCESSED

    readings = []
    while True:
        try:
            temp_data_unprocessed = get_data(arduino_port)
            #print(temp_data_unprocessed)
            celsius = raw_to_celsius(temp_data_unprocessed)

            # BOUNCER: only clean readings go into the average (rejects go to data/rejects.csv)

            if check_reading(celsius):
                readings.append(celsius)

            # AVERAGES THE READINGS

            if len(readings) == 20:
                smoothing = smooth_data(readings) # call helper func
                print("Average of last 20:", smoothing)
                save_reading("temp", smoothing)
                readings.clear() # clear list, start again <https://www.geeksforgeeks.org/python/different-ways-to-clear-a-list-in-python/>

                # FAN LOGIC

                mode = get_mode()
                if mode == "ON":
                    FAN = 1
                elif mode == "OFF":
                    FAN = 0
                else:
                    
                    if smoothing >= 24:
                        FAN = 1
                    elif smoothing <= 22:
                        FAN = 0
                    
                control(FAN)
                print(mode, FAN)         

        # CONTACT GAV
        
        except:
            print("Something happened, contact the network admin")
            break


if __name__ == "__main__":
    main()

