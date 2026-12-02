from flask import Flask, render_template, request
from helpers.latest_reading import get_latest
from helpers.temp_last_hour import temp_hour
from helpers.get_time_get_temp import get_time_get_temp
from helpers.draw_chart import draw_chart
from helpers.latest_latency import get_latest_latency 
from helpers.pi_health import get_cpu, get_memory, get_disk, get_cpu_temp
from helpers.get_news import get_news
from helpers.port_scanner import port_scan
from helpers.get_weather import get_weather
from helpers.wifi_scan import wifi_scan
from helpers.fan_mode import get_mode, set_mode
from helpers.fan import control

app = Flask(__name__)

@app.route("/")
def home():
    latest = get_latest()
    current_temp = latest[0]
    temp_time = latest[1]
    stats = temp_hour() # stats in a tuple

    if stats is None:
        return "No readings in the last hour"

    max_temp, min_temp, average_temp, median = stats # assign each tuple position a value
    
    data = get_time_get_temp()
    if data is not None:
        times, temps = data
        draw_chart(times, temps)
    
    return render_template("index.html",
                           current=current_temp,
                           temp_time=temp_time,
                           max_temp=max_temp,
                           min_temp=min_temp,
                           average_temp=round(average_temp, 2),
                           median=round(median, 2))

@app.route("/stats")
def stats():
    
    # Latency Info
    latest_latency = get_latest_latency()
    current_latency = latest_latency[0]
    latency_time = latest_latency[1]

    # Pi Stats info
    cpu = get_cpu()
    cpu_temp = get_cpu_temp()
    memory = get_memory()
    disk = get_disk()

    return render_template("pi_stats.html",
                            current_latency=current_latency,
                            latest_time=latency_time,
                            cpu=cpu,
                            cpu_temp=cpu_temp,
                            memory=memory,
                            disk=disk
                            )

@app.route("/news")
def news():
    
    # Latency Info
    news_list=get_news()

    return render_template("news.html",
                            news_list=news_list
                            )

@app.route("/wifi_scan")
def wifi_scanner():
    
    # GET LIST OF NETWORKS
    networks, message = wifi_scan()

    return render_template("wifi.html",
                           networks=networks,
                           message=message
                            )



@app.route("/control", methods=["GET", "POST"])
def control_room():

    message = ""

    if request.method == "POST":
        requested_mode = request.form["mode"]
        set_mode(requested_mode)
        if requested_mode == "ON":
            test = control(1)
            if not test:
                message = "Couldn't Connect to the fan"
        if requested_mode == "OFF":
            test = control(0)
            if not test:
                message = "Couldn't Connect to the fan"
    current_mode = get_mode()

    return render_template("control.html",
                            current_mode=current_mode,
                            message=message
                            )


@app.route("/port_scan", methods=["GET", "POST"])
def scanner():
    results = []
    error = ""
    if request.method == "POST":
        host = request.form["host"]
        results = port_scan(host)

        if results is None:
            error = "Not a valid IP"
            results = []

    return render_template("port_scan.html",
                            results=results,
                            error=error)

@app.route("/weather")
def weather():
    
    temp, feels_like, humidity, pressure, wind_speed = get_weather()
    

    return render_template("weather.html",
                            temp=temp,
                            feels_like=feels_like,
                            humidity=humidity,
                            pressure=pressure,
                            wind_speed=wind_speed
                            )



if __name__ == "__main__":
    # ---- DEV ONLY: live reload while building. Delete this block when done ----
    from livereload import Server
    app.config["TEMPLATES_AUTO_RELOAD"] = True  # re-read templates on every request
    server = Server(app.wsgi_app)               # wrap the Flask app
    server.watch("templates/")                  # refresh browser when a template is saved
    server.watch("static/*.css")                     # ...or when the CSS is saved
    server.serve(host="0.0.0.0", port=5000)
    # ---- END DEV ONLY ----

    # When finished, put this line back on its own:
    # app.run(host="0.0.0.0")
