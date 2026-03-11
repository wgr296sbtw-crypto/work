import os
import requests
from flask import Flask, render_template, request, redirect, url_for
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

app = Flask(__name__)
API_KEY = os.getenv('OPENWEATHER_API_KEY')

def get_weather(city):
    """Fetch weather data from OpenWeatherMap API"""
    if not API_KEY:
        return None, "API key not configured. Please add OPENWEATHER_API_KEY to .env"

    try:
        url = f"https://api.openweathermap.org/data/2.5/weather"
        params = {
            'q': city,
            'appid': API_KEY,
            'units': 'metric'
        }
        response = requests.get(url, params=params, timeout=5)

        if response.status_code == 404:
            return None, f"City '{city}' not found. Please try another city."
        elif response.status_code == 401:
            return None, "Invalid API key. Please check your OpenWeatherMap API key."
        elif response.status_code == 429:
            return None, "API rate limit reached. Please try again later."
        elif response.status_code != 200:
            return None, "Error fetching weather data. Please try again."

        data = response.json()

        weather_data = {
            'city': data['name'],
            'country': data['sys']['country'],
            'temperature': round(data['main']['temp']),
            'feels_like': round(data['main']['feels_like']),
            'description': data['weather'][0]['main'],
            'icon': data['weather'][0]['icon'],
            'humidity': data['main']['humidity'],
            'wind_speed': round(data['wind']['speed'], 1),
            'sunrise': datetime.fromtimestamp(data['sys']['sunrise']).strftime('%H:%M'),
            'sunset': datetime.fromtimestamp(data['sys']['sunset']).strftime('%H:%M'),
        }

        return weather_data, None

    except requests.exceptions.Timeout:
        return None, "Request timed out. Please check your internet connection."
    except requests.exceptions.ConnectionError:
        return None, "Connection error. Please check your internet connection."
    except Exception as e:
        return None, f"An error occurred: {str(e)}"

@app.route('/')
def index():
    """Display the search form"""
    return render_template('index.html')

@app.route('/weather', methods=['POST'])
def weather():
    """Handle weather search"""
    city = request.form.get('city', '').strip()

    if not city:
        return render_template('index.html', error='Please enter a city name.')

    weather_data, error = get_weather(city)

    if error:
        return render_template('index.html', error=error)

    return render_template('weather.html', weather=weather_data)

if __name__ == '__main__':
    app.run(debug=True)
