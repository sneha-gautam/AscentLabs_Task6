
import tkinter as tk
from tkinter import ttk, messagebox
import requests

def weather():
    city = city_name.get().strip()

    if not city:
        messagebox.showwarning("Warning", "Enter city name")
        return

    try:
        # Find city location
        url = "https://geocoding-api.open-meteo.com/v1/search"
        data = requests.get(url, params={"name": city, "count": 1},
                            timeout=10).json()

        if not data.get("results"):
            messagebox.showerror("Error", "City not found")
            return

        place = data["results"][0]
        name = place["name"]
        lat = place["latitude"]
        lon = place["longitude"]

        # Get weather
        url = "https://api.open-meteo.com/v1/forecast"
        data = requests.get(url, params={
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weather_code"
        }, timeout=10).json()["current"]

        temp = data["temperature_2m"]
        feels = data["apparent_temperature"]
        humidity = data["relative_humidity_2m"]
        wind = data["wind_speed_10m"]
        code = data["weather_code"]

        if code == 0:
            sky = "Clear"
        elif code in [1, 2, 3]:
            sky = "Cloudy"
        elif code in [45, 48]:
            sky = "Foggy"
        elif 51 <= code <= 67 or 80 <= code <= 82:
            sky = "Rainy"
        elif 71 <= code <= 77 or code in [85, 86]:
            sky = "Snowy"
        elif code in [95, 96, 99]:
            sky = "Thunderstorm"
        else:
            sky = "Unknown"

        # Get AQI
        url = "https://air-quality-api.open-meteo.com/v1/air-quality"

        try:
            air = requests.get(url, params={
                "latitude": lat,
                "longitude": lon,
                "current": "us_aqi"
            }, timeout=10).json()

            aqi = air["current"]["us_aqi"]

        except (requests.RequestException, KeyError, ValueError):
            aqi = None

        if aqi is None:
            aqi, quality = "N/A", "Unavailable"
        elif aqi <= 50:
            quality = "Good"
        elif aqi <= 100:
            quality = "Moderate"
        elif aqi <= 150:
            quality = "Sensitive groups at risk"
        elif aqi <= 200:
            quality = "Unhealthy"
        elif aqi <= 300:
            quality = "Very Unhealthy"
        else:
            quality = "Hazardous"

        # Display result
        result.config(text=f"{name}\n{temp}°C | {sky}")

        info.config(text=f"Feels like: {feels}°C\n"
                         f"Humidity: {humidity}%\n"
                         f"Wind: {wind} km/h\n"
                         f"US AQI: {aqi} - {quality}")

        # Add or update city
        city_id = str(place["id"])
        row = (name, temp, feels, humidity, wind, sky, aqi)

        if table.exists(city_id):
            table.item(city_id, values=row)
        else:
            table.insert("", "end", iid=city_id, values=row)

    except (requests.RequestException, KeyError, ValueError):
        messagebox.showerror("Error", "Unable to get weather")


def clear():
    for row in table.get_children():
        table.delete(row)


# GUI
root = tk.Tk()
root.title("Weather App")
root.geometry("900x550")
root.config(bg="#EAF1FA")

tk.Label(root, text="Live Weather Check",
         font=("Arial", 25, "bold"), bg="#EAF1FA").pack(pady=10)

city_name = tk.Entry(root, width=30)
city_name.pack(pady=5)

tk.Button(root, text="Check Weather", command=weather).pack()

box = tk.Frame(root, bg="#254E70")
box.pack(fill="x", padx=20, pady=15)

result = tk.Label(box, text="Enter a city name",
                  font=("Arial", 24), bg="#254E70", fg="white")
result.pack(side="left", padx=20, pady=20)

info = tk.Label(box, font=("Arial", 14), justify="left",
                bg="#254E70", fg="white")
info.pack(side="right", padx=20, pady=10)

tk.Label(root, text="Compare Cities", font=("Arial", 18),
         bg="#EAF1FA").pack(pady=5)

cols = ("City", "Temp °C", "Feels °C", "Humidity %",
        "Wind km/h", "Condition", "US AQI")

table = ttk.Treeview(root, columns=cols, show="headings", height=5)

for c in cols:
    table.heading(c, text=c)
    table.column(c, width=100, anchor="center")

table.pack(fill="both", expand=True, padx=20)

tk.Button(root, text="Clear Table", command=clear).pack(pady=10)

tk.Label(root, text="Data: Open-Meteo & CAMS",
         bg="#EAF1FA").pack(pady=5)

root.mainloop()
