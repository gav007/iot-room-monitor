def set_mode(mode):

    with open("data/fan_mode.txt", "w") as file:
        file.write(mode)

def get_mode():
    
    try:
        with open("data/fan_mode.txt", "r") as file:
            mode = file.read().strip()
        return mode
    except FileNotFoundError:
        return "AUTO"