import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta
import pytz
from geopy.geocoders import Nominatim
from streamlit_js_eval import get_geolocation
from streamlit_autorefresh import st_autorefresh

# --- PAGE CONFIG ---
st.set_page_config(page_title="Iftar & Sahoor Tracker", page_icon="🌙", layout="centered")

# --- SESSION STATE INITIALIZATION ---
if "water_count" not in st.session_state:
    st.session_state.water_count = 0
if "tasbeeh_count" not in st.session_state:
    st.session_state.tasbeeh_count = 0

def increment_water():
    if st.session_state.water_count < 8:
        st.session_state.water_count += 1

def reset_water():
    st.session_state.water_count = 0

def increment_tasbeeh():
    st.session_state.tasbeeh_count += 1

def reset_tasbeeh():
    st.session_state.tasbeeh_count = 0

# --- API & DATA LOGIC ---
METHODS = {
    "University of Islamic Sciences, Karachi": 1,
    "Islamic Society of North America (ISNA)": 2,
    "Muslim World League (MWL)": 3,
    "Umm Al-Qura University, Makkah": 4,
    "Egyptian General Authority of Survey": 5
}

@st.cache_data(ttl=3600, show_spinner=False)
def fetch_prayer_times(lat, lon, method_id, date_str):
    url = f"http://api.aladhan.com/v1/timings/{date_str}?latitude={lat}&longitude={lon}&method={method_id}"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()['data']
    except requests.exceptions.RequestException as e:
        return None

@st.cache_data(ttl=86400, show_spinner=False)
def fetch_monthly_calendar(lat, lon, method_id, month, year):
    url = f"http://api.aladhan.com/v1/calendar/{year}/{month}?latitude={lat}&longitude={lon}&method={method_id}"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()['data']
    except requests.exceptions.RequestException as e:
        return None

def parse_api_time(time_str, date_obj, tz):
    # API returns time like "05:14 (+05)" - strip the timezone bit
    clean_time = time_str.split(" ")[0]
    time_obj = datetime.strptime(clean_time, "%H:%M").time()
    return tz.localize(datetime.combine(date_obj, time_obj))

# --- SIDEBAR SETTINGS ---
st.sidebar.title("⚙️ App Settings")
use_gps = st.sidebar.checkbox("Use Live GPS Location", value=False)
manual_city = st.sidebar.text_input("Or Enter City Manually", "Karachi")
method_name = st.sidebar.selectbox("Calculation Method", list(METHODS.keys()))
ehtiyat = st.sidebar.slider("Safety Buffer (Ehtiyat) in mins", 0, 5, 0, help="Subtracts from Sahoor, adds to Iftar.")

# --- LOCATION RESOLUTION ---
lat, lon = None, None

if use_gps:
    loc = get_geolocation()
    if loc:
        lat = loc['coords']['latitude']
        lon = loc['coords']['longitude']
    else:
        st.sidebar.warning("GPS unavailable or permission denied. Falling back to manual city.")

if not lat or not lon:
    try:
        geolocator = Nominatim(user_agent="ramadan_tracker_app")
        location = geolocator.geocode(manual_city)
        if location:
            lat, lon = location.latitude, location.longitude
        else:
            st.error(f"Could not find coordinates for {manual_city}. Using default (Karachi).")
            lat, lon = 24.8607, 67.0011
    except Exception as e:
        st.error("Geocoding service unavailable. Using default (Karachi).")
        lat, lon = 24.8607, 67.0011

# --- AUTO REFRESH FOR LIVE COUNTDOWN ---
# Ticks every 1000ms (1 second). Limit is set to None.
st_autorefresh(interval=1000, limit=None, key="live_countdown")

# --- MAIN LOGIC ---
if lat and lon:
    # We need UTC time to figure out the local date safely
    utc_now = datetime.utcnow()
    date_str = utc_now.strftime("%d-%m-%Y")
    
    data_today = fetch_prayer_times(lat, lon, METHODS[method_name], date_str)
    
    if data_today:
        tz_str = data_today['meta']['timezone']
        tz = pytz.timezone(tz_str)
        local_now = datetime.now(tz)
        local_date = local_now.date()
        
        # Parse Today's Times
        fajr_today = parse_api_time(data_today['timings']['Fajr'], local_date, tz) - timedelta(minutes=ehtiyat)
        maghrib_today = parse_api_time(data_today['timings']['Maghrib'], local_date, tz) + timedelta(minutes=ehtiyat)
        
        # Logic to determine fasting state and next target
        if local_now < fajr_today:
            state = "Non-Fasting"
            target_time = fajr_today
            event_name = "Sahoor Ends"
            greeting = "Preparing for the fast. Have a blessed Sahoor! 🍽️"
        elif local_now < maghrib_today:
            state = "Fasting"
            target_time = maghrib_today
            event_name = "Iftar Starts"
            greeting = "May your fast be accepted. Wishing you a blessed Iftar! 🌙"
        else:
            # Need tomorrow's Fajr
            tomorrow_date = local_date + timedelta(days=1)
            data_tomorrow = fetch_prayer_times(lat, lon, METHODS[method_name], tomorrow_date.strftime("%d-%m-%Y"))
            fajr_tomorrow = parse_api_time(data_tomorrow['timings']['Fajr'], tomorrow_date, tz) - timedelta(minutes=ehtiyat)
            
            state = "Non-Fasting"
            target_time = fajr_tomorrow
            event_name = "Sahoor Ends (Tomorrow)"
            greeting = "Alhamdulillah for today's fast. Rest and hydrate! 💧"

        time_diff = target_time - local_now
        total_seconds = int(time_diff.total_seconds())
        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        
        # --- UI LAYOUT ---
        st.markdown(f"<h3 style='text-align: center; color: #00b4d8;'>{greeting}</h3>", unsafe_allow_html=True)
        
        tab1, tab2, tab3 = st.tabs(["⏱️ Tracker", "📅 Monthly Calendar", "📿 Tools"])
        
        with tab1:
            st.markdown("<br>", unsafe_allow_html=True)
            # Large Central Countdown CSS
            st.markdown(f"""
                <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; 
                            background-color: #1e293b; padding: 30px; border-radius: 20px; 
                            box-shadow: 0 4px 6px rgba(0,0,0,0.3);">
                    <h4 style="margin: 0; color: #94a3b8;">Countdown to {event_name}</h4>
                    <h1 style="font-size: 4rem; margin: 10px 0; color: #f8fafc; font-family: monospace;">
                        {hours:02d} : {minutes:02d} : {seconds:02d}
                    </h1>
                    <span style="color: #38bdf8; font-weight: bold; font-size: 1.2rem;">Currently: {state}</span>
                </div>
            """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            col1, col2 = st.columns(2)
            col1.metric("Sahoor Time", fajr_today.strftime("%I:%M %p"))
            col2.metric("Iftar Time", maghrib_today.strftime("%I:%M %p"))
            
            st.info("**Dua for Breaking Fast:**\n\nاللَّهُمَّ إِنِّي لَكَ صُمْتُ، وَبِكَ آمَنْتُ، وَعَلَيْكَ تَوَكَّلْتُ، وَعَلَى رِزْقِكَ أَفْطَرْتُ\n\n*O Allah, I fasted for You, believed in You, put my trust in You, and broke my fast with Your provision.*")

        with tab2:
            st.subheader(f"Timetable for {local_now.strftime('%B %Y')}")
            month_data = fetch_monthly_calendar(lat, lon, METHODS[method_name], local_now.month, local_now.year)
            if month_data:
                calendar_rows = []
                for day in month_data:
                    date_val = day['date']['readable']
                    fajr_val = day['timings']['Fajr'].split(" ")[0]
                    maghrib_val = day['timings']['Maghrib'].split(" ")[0]
                    calendar_rows.append({"Date": date_val, "Sahoor Ends": fajr_val, "Iftar Starts": maghrib_val})
                df = pd.DataFrame(calendar_rows)
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.error("Failed to load monthly calendar.")

        with tab3:
            st.subheader("Daily Tools")
            
            # Hydration Tracker
            st.write("### 💧 Hydration Tracker (Goal: 8 Glasses)")
            progress_val = st.session_state.water_count / 8.0
            st.progress(progress_val)
            st.write(f"**{st.session_state.water_count} / 8** Glasses")
            
            c1, c2 = st.columns(2)
            c1.button("➕ Drink Water", on_click=increment_water, use_container_width=True)
            c2.button("🔄 Reset Water", on_click=reset_water, use_container_width=True)
            
            st.divider()
            
            # Digital Tasbeeh
            st.write("### 📿 Digital Tasbeeh")
            st.markdown(f"<h1 style='text-align: center; font-size: 3rem;'>{st.session_state.tasbeeh_count}</h1>", unsafe_allow_html=True)
            
            c3, c4 = st.columns(2)
            c3.button("Count (+1)", on_click=increment_tasbeeh, use_container_width=True, type="primary")
            c4.button("Reset Counter", on_click=reset_tasbeeh, use_container_width=True)

    else:
        st.error("Failed to fetch data from Aladhan API. Please check your connection or parameters.")