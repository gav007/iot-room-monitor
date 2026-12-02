import serial
import time

def open_port():

    trying = 5

    while trying != 0:

        try:
            # returns the Bluetooth connection
            arduino = serial.Serial("/dev/rfcomm0")

            return arduino

        except:

            print("Retrying... ..  .... ..")

            time.sleep(2)

            trying -= 1

    print("Failed to Connect")



def get_data(port):

    
    line = port.readline()
    text = line.strip()
    decoded_text = int(text.decode())
        
    return decoded_text
