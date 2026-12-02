def get_latest():

    import sqlite3

    connection = sqlite3.connect("data/sensor.db") # open database
    cursor = connection.cursor() # create cursor
    cursor.execute(
       """SELECT value, datetime(timestamp, 'localtime')
         FROM readings
         WHERE sensor = 'temp'
         ORDER BY id DESC LIMIT 1"""
    )
    row = cursor.fetchone()
    connection.close()

    return row
