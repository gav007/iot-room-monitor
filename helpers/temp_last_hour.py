def temp_hour():

    import sqlite3
    import statistics

    readings = []

    # CONNECT TO OUR MINI DATABASE
    connection = sqlite3.connect("data/sensor.db")
    cursor = connection.cursor()

    # GETS THE LAST 1 HOURS WORTH OF TEMP READINGS
    command1 = """SELECT value FROM readings
                  WHERE timestamp >= datetime('now', '-1 hour') AND sensor = 'temp';"""
    cursor.execute(command1)
    temps = cursor.fetchall()
    connection.close()


    for temp in temps:
        readings.append(temp[0])

    if len(readings) == 0:
        return None

    max_temp = max(readings)
    min_temp = min(readings)
    average_temp = statistics.mean(readings)
    median = statistics.median(readings)

    return max_temp, min_temp, average_temp, median


