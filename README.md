# IoT Room Monitor

A Raspberry Pi 5 that watches the temperature of a room, saves it to a database,
shows it on a web dashboard, and switches a fan on and off by itself.

Built as my final-year IoT module project (TU Dublin, 2026): an Arduino reads the
sensor, the Pi does the thinking, and an ESP32 drives the fan over Wi-Fi.

![Dashboard](docs/screenshots/home.png)

## What it does

- **Reads the room temperature** from an LM35 sensor on an Arduino, sent to the Pi over Bluetooth.
- **Smooths the readings**: 20 readings are averaged before anything is saved, so the data isn't jumpy.
- **Saves everything** to a SQLite database (temperature, plus network latency to Google DNS).
- **Controls a fan automatically**: on at 24 °C, off at 22 °C (the gap stops it flicking on and off).
- **Manual override** from the Control Room page: Fan ON, Fan OFF, or AUTO.
- **Web dashboard** (Flask) with:
  - live temperature, plus max / min / average / median for the last hour
  - a chart of the last 24 hours
  - Pi health: CPU, memory, disk, CPU temperature, internet latency
  - a Wi-Fi scanner with signal strength and an estimated distance to each router
  - a simple port scanner that explains what each open port is for
  - local weather (OpenWeather API) and Irish news headlines (RTÉ RSS feed)

## How it fits together

```mermaid
flowchart LR
    LM35["LM35 sensor"] --> ARD["Arduino<br/>reads the sensor"]
    ARD -- "Bluetooth (HC-05)" --> PI["Raspberry Pi 5<br/>main.py"]
    PI --> DB[("SQLite<br/>sensor.db")]
    DB --> WEB["Flask dashboard<br/>app.py :5000"]
    WEB --> USER["Browser"]
    PI -- "UDP '1' / '0'<br/>(Wi-Fi)" --> ESP["ESP32<br/>fan server"]
    ESP --> DRV["L293D driver"] --> FAN["Fan"]
    ESP --> BUZ["Buzzer<br/>beeps when the fan starts"]
    WEB -- "Fan ON / OFF / AUTO" --> MODE["fan_mode.txt"]
    MODE --> PI
```

## The main loop (`main.py`)

```mermaid
flowchart TD
    A["Start: open the Bluetooth port<br/>+ start the latency thread"] --> B["Read one value from the Arduino"]
    B --> C["Convert raw value to °C"]
    C --> D["Add to the list"]
    D --> E{"20 readings yet?"}
    E -- No --> B
    E -- Yes --> F["Average them and save to the database"]
    F --> G{"Fan mode?"}
    G -- ON --> H["Fan = 1"]
    G -- OFF --> I["Fan = 0"]
    G -- AUTO --> J{"Temperature"}
    J -- "≥ 24 °C" --> H
    J -- "≤ 22 °C" --> I
    J -- "in between" --> K["Keep the fan as it is"]
    H --> L["Send the fan state to the ESP32"]
    I --> L
    K --> L
    L --> M["Clear the list"]
    M --> B
```

The fan state is sent after every average (about every 5 seconds), even if it hasn't changed.
That doubles as a heartbeat: if the ESP32 hears nothing for 30 seconds, it turns the fan off
by itself, so a crashed Pi can never leave the fan running.

## The dashboard (`app.py`)

```mermaid
flowchart LR
    B["Browser asks for a page"] --> R{"Which page?"}
    R -- "/" --> T["Read the database:<br/>latest, last hour, last 24 h"] --> CH["Draw the chart<br/>(matplotlib)"]
    R -- "/control" --> FM["Read or change<br/>fan_mode.txt"]
    R -- "/stats" --> PS["psutil + latest latency"]
    R -- "/wifi_scan" --> NM["nmcli Wi-Fi list"]
    R -- "/port_scan" --> SC["TCP connect test<br/>on common ports"]
    R -- "/weather" --> OW["OpenWeather API"]
    R -- "/news" --> RSS["RTÉ RSS feed"]
    CH --> P["HTML page from templates/"]
    FM --> P
    PS --> P
    NM --> P
    SC --> P
    OW --> P
    RSS --> P
```

## Screenshots

| Pi health | Weather | Control Room |
|---|---|---|
| ![Pi stats](docs/screenshots/stats.png) | ![Weather](docs/screenshots/weather.png) | ![Control Room](docs/screenshots/control.png) |

## Project layout

```
app.py              Flask dashboard (all the web pages)
main.py             The main loop: read -> average -> save -> fan
data/connect.py     save_reading(): writes one row to the database
helpers/            One small job per file:
  stream_data.py      open the Bluetooth port, read a line
  convert.py          raw Arduino value -> °C
  smooth_data_variance.py  average of the readings
  fan.py              send '1' / '0' to the ESP32 over UDP
  fan_mode.py         read / write ON, OFF or AUTO
  latency_check.py    ping 8.8.8.8 about once a minute and save the result
  temp_last_hour.py, latest_reading.py, get_time_get_temp.py  database queries
  draw_chart.py       the 24-hour chart
  pi_health.py, wifi_scan.py, port_scanner.py, get_weather.py, get_news.py
templates/          HTML pages (Jinja), one per dashboard page
static/             CSS + the chart image
notes/              My SQL cheat sheet
```

## Database

One table, `readings`, in `data/sensor.db`:

| column | type | example |
|---|---|---|
| id | INTEGER (primary key) | 1 |
| timestamp | DATETIME (filled in automatically) | 2026-12-02 22:39:58 |
| sensor | TEXT | `temp` or `latency` |
| value | REAL | 21.31 |

Create it once with:

```sql
CREATE TABLE readings (
    id INTEGER PRIMARY KEY,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    sensor TEXT NOT NULL,
    value REAL NOT NULL
);
```

## Running it

On the Raspberry Pi (Python 3.13):

```bash
python3 -m venv mods
source mods/bin/activate
pip install -r requirements.txt

# weather needs a free OpenWeather key
echo "OPENWEATHER_KEY=your_key_here" > .env

# pair the HC-05 and bind it to /dev/rfcomm0 first, then:
python3 main.py      # the sensor + fan loop
python3 app.py       # the dashboard on http://<pi-ip>:5000
```

The Wi-Fi scanner expects a USB Wi-Fi adapter on `wlan1`.
The fan board is found by name (`fanboard.local`), so it works on any network the Pi and ESP32 share.

## Hardware

- Raspberry Pi 5 (8 GB)
- Arduino + LM35 temperature sensor (using the Arduino's 1.1 V internal reference for accuracy)
- HC-05 Bluetooth module (Arduino -> Pi)
- ESP32 running MicroPython (UDP fan server on port 6000)
- L293D motor driver, a small DC fan and a buzzer

## Things I learned

- The LM35 read about 2 °C too high on the Arduino's 5 V reference (the board was really giving 4.6 V).
  Switching to the internal 1.1 V reference fixed it.
- A MOSFET (IRF520) only half-switched on the ESP32's 3.3 V, so the fan slowed but never stopped.
  An L293D driver switches it cleanly.
- Moving the breadboard or a loose sensor wire causes big spikes in the data, so clean data matters
  as much as collecting it.

## What's next

- Filter out bad readings before they reach the database (spikes, impossible values),
  and keep the rejected ones for training an anomaly-detection model.
- Machine learning on the clean data: spotting unusual temperature patterns.
- More sensors (humidity, motion) and PWM fan speed instead of just on/off.
