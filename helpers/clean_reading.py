"""
Bouncer for temperature readings (2 Dec 2026).

Every single reading is checked BEFORE it goes into the 20-reading average,
so only clean data ever reaches the database.

Three checks:
  1. Sanity check: below MIN_TEMP or above MAX_TEMP is impossible indoors -> rejected.
  2. Jump check:   more than MAX_JUMP away from the median (middle value) of the
                   last good readings -> rejected. This is a "robust z-score":
                   the median isn't fooled by one spike the way an average is.
  3. Rejects file: every rejected reading is written to data/rejects.csv with the
                   time and the reason (labelled bad data for machine learning later).

Safety net: if STUCK_LIMIT readings in a row are rejected by the jump check,
the room really has changed (or the buffer started with bad values), so the
buffer is emptied and starts again.
"""

import csv
import os
import statistics
from datetime import datetime

# SETTINGS (change these to tune the bouncer)

MIN_TEMP = 5.0        # degrees C - colder than this is impossible in the room
MAX_TEMP = 45.0       # degrees C - hotter than this is impossible in the room
MAX_JUMP = 1.5        # degrees C - most a reading can be away from the recent median
BUFFER_SIZE = 10      # how many recent good readings we remember
MIN_TO_JUDGE = 5      # need at least this many good readings before the jump check starts
STUCK_LIMIT = 10      # this many jump-rejections in a row -> empty the buffer and start again
REJECTS_FILE = "data/rejects.csv"

# STATE (kept between calls)

good_readings = []    # list of float: the last BUFFER_SIZE good readings
rejected_in_a_row = 0 # int: how many jump-rejections in a row


def save_reject(value, reason, median):
    """
    Write one rejected reading to the rejects file.

    value  (float): the rejected temperature
    reason (str):   why it was rejected ("too low", "too high", "jump")
    median (float or None): the median of the good readings at the time
    returns: None
    """
    new_file = not os.path.exists(REJECTS_FILE)
    with open(REJECTS_FILE, "a", newline="") as file:
        writer = csv.writer(file)
        if new_file:
            writer.writerow(["time", "value", "reason", "median_at_the_time"])
        writer.writerow([datetime.now().isoformat(timespec="seconds"), value, reason, median])


def check_reading(celsius):
    """
    Decide if one temperature reading is clean.

    celsius (float): the new reading in degrees C
    returns: bool - True if the reading is clean, False if it was rejected
    """
    global rejected_in_a_row

    # 1. SANITY CHECK

    if celsius < MIN_TEMP:
        save_reject(celsius, "too low", None)
        return False
    if celsius > MAX_TEMP:
        save_reject(celsius, "too high", None)
        return False

    # 2. JUMP CHECK (only once we have enough good readings to compare with)

    if len(good_readings) >= MIN_TO_JUDGE:
        median = statistics.median(good_readings)
        distance = abs(celsius - median)

        if distance > MAX_JUMP:
            save_reject(celsius, "jump", round(median, 2))
            rejected_in_a_row = rejected_in_a_row + 1

            # SAFETY NET: too many in a row means the room really changed
            if rejected_in_a_row >= STUCK_LIMIT:
                print("Bouncer: lots of jumps in a row, starting the buffer again")
                good_readings.clear()
                rejected_in_a_row = 0
            return False

    # CLEAN: remember it, forget the oldest if the buffer is full

    rejected_in_a_row = 0
    good_readings.append(celsius)
    if len(good_readings) > BUFFER_SIZE:
        good_readings.pop(0)   # remove the oldest reading (index 0)
    return True
