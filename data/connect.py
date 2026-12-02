import sqlite3

def save_reading(sensor, value):
    # connect to db
    connection = sqlite3.connect("data/sensor.db")
    # cursor to run commands
    cursor = connection.cursor()
    # execute sql table
    cursor.execute(
        "INSERT INTO readings(sensor, value) VALUES(?, ?)",
        (sensor, value)
    )
    connection.commit()
    connection.close()
