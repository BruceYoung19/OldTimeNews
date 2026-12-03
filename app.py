from flask import Flask,render_template,request,jsonify
from datetime import date, datetime, timedelta
from icalendar import Calendar
import os
import requests

from dotenv import load_dotenv
import json 

load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")

# Auckland coordinates
LATITUDE = -36.8485
LONGITUDE = 174.7633

# For secrets
#import configparser
#import httpx
#import requests

def getapikey():
    config = configparser.ConfigParser()
    config.read("secrets.ini")
    return config["news"]["api_key"]

app = Flask(__name__)

@app.route('/')
def home():
    today = date.today()
    return render_template('main.html', today_date=today)

@app.route('/search')
def search():
    return render_template('search.html')

@app.route('/submit',methods=['POST','GET'])
def submit():
    today = date.today()
    subject = request.form['search_subject']

    api_url = "https://newsapi.org/v2/everything?q="+subject+"&apiKey="+getapikey()
    
    response = requests.get(api_url)
    data = response.json()
    
    status = data.get('status')
    articles = data.get('articles',[])
    # TODO: Need to set a condiion for this to break if not complete, Filter for the news websites
    return render_template('submit.html',news=articles,num=data.get('totalResults'),subject=subject,date=today)

@app.route('/test_search')
def test_search():
    return render_template('test_search.html')

@app.route('/test',methods=['POST','GET'])
def test_data():
    
    subject = request.form['search_subject']

    api_url = "https://newsapi.org/v2/everything?q="+subject+"&apiKey="+getapikey()
    
    response = requests.get(api_url)
    news_posts = response.json()    
    articles = news_posts.get('articles',[])
    
    return render_template('test.html',posts=articles,subject=subject)

@app.route('/cs')
def chinese_style():
    today = date.today()

    if not API_KEY:
        return "API key is missing. Check your .env file.", 500

    # OpenWeather API endpoint
    url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "lat": LATITUDE,
        "lon": LONGITUDE,
        "appid": API_KEY,
        "units": "metric"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        # Extract weather information
        weather = {
            "city": data["name"],
            "country": data["sys"]["country"],
            "temperature": round(data["main"]["temp"]),
            "feels_like": round(data["main"]["feels_like"]),
            "humidity": data["main"]["humidity"],
            "wind_speed": data["wind"]["speed"],
            "description": data["weather"][0]["description"].title(),
            "icon": data["weather"][0]["icon"]
        }
    finally:
        print("")

    with open('2026.ics', 'rb') as f:
        cal = Calendar.from_ical(f.read())

    events = []

    for event in cal.walk('VEVENT'):
        start = event.get('DTSTART').dt
        end = event.get('DTEND')

        if isinstance(start, datetime):
            start = start.date()

        if end:
            end = end.dt
            if isinstance(end, datetime):
                end = end.date()
        else:
            end = start + timedelta(days=1)

        if start <= today < end:
            events.append(str(event.get('SUMMARY')))

    event_text = " | ".join(events) if events else "No Events Today"

    return render_template('chinese-style.html',today_date=today, events=event_text,weather=weather)

if __name__ == '__main__':
    app.run(debug=True,host="0.0.0.0",port="5000")
