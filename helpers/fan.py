import socket

def control(value):

    FAN_ON = 0
    PI_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    ESP32 = "fanboard.local"   # found by name on any Wi-Fi (was 192.168.0.153)
    PORT = 6000
    try:
        PI_sock.connect((ESP32, PORT))
        
        if value == 1:
            FAN_ON=1
            fan_on_str = str(FAN_ON)
            data_bytes = fan_on_str.encode()
            PI_sock.sendall(data_bytes)
        else:
            FAN_ON=0
            fan_on_str = str(FAN_ON)
            data_bytes = fan_on_str.encode()
            PI_sock.sendall(data_bytes)
        return True
    except OSError as e:
        print("Can't connect to control fan", e)
        return False
    

