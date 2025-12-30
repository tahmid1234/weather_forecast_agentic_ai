import requests
from dotenv import load_dotenv
import os
load_dotenv()
API_KEY = os.getenv("OPENWEATHER_API_KEY")
# print(API_KEY)
def get_weather_confition(city):
    url = f"http://api.openweathermap.org/geo/1.0/direct?q={city},&limit=1&&appid={API_KEY}"
    response = requests.get(url)
    if response.status_code != 200:
        return "Could not fetch location."
    
    geo_data = response.json()
    if not geo_data:
        return "No matching location found."

    lat = geo_data[0]["lat"]
    lon = geo_data[0]["lon"]
    
    weather_url = f'https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&limit=1&appid={API_KEY}'
    weth_res = requests.get(weather_url)
    if weth_res.status_code != 200:
        return "Could not fetch weather"
    weather_data =weth_res.json()
    # print(weather_data)
    temp = weather_data["main"]["temp"]
    desc = weather_data["weather"][0]["description"]

    return f"The weather in {city} is {desc} with {temp}°C."
# print(get_weather_confition('London'))