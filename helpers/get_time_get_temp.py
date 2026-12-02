def get_time_get_temp():

    import sqlite3

    times = []
    temps = []

    connection = sqlite3.connect("data/sensor.db")
    cursor = connection.cursor()

    command1 = """SELECT datetime(timestamp, 'localtime'), value
                  FROM readings
                  WHERE timestamp >= datetime('now', '-24 hours')
                  AND sensor = 'temp'
                  ORDER BY id"""


    cursor.execute(command1)


    rows = cursor.fetchall()

    if len(rows) == 0:
        return None
    
    connection.close()

    for row in rows:
        times.append(row[0])
        temps.append(row[1])

    

    
    return times, temps


