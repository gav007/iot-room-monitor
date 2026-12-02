import psutil

def get_cpu():
    cpu = psutil.cpu_percent(interval=1)
    return cpu

def get_memory():
    memory = psutil.virtual_memory().percent
    return memory

def get_disk():
    disk = psutil.disk_usage("/").percent
    return disk

def get_cpu_temp():
    cpu_temp = psutil.sensors_temperatures()["cpu_thermal"][0].current
    return cpu_temp
