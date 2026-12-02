import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime


def draw_chart(times, temps):
    
    dates = []
    for time in times:
        dates.append(datetime.strptime(time, "%Y-%m-%d %H:%M:%S"))

    fig, ax = plt.subplots(figsize=(10,4))
    ax.plot(dates, temps)
    ax.set_title("Temperature Over the Last 24 Hours")
    ax.set_xlabel("Time")
    ax.set_ylabel("Temp")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax.grid(True)

    fig.savefig("static/history.png")
    plt.close(fig)
    