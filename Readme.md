# 🌙 Iftar & Sahoor Tracker

A high-precision, location-aware web application designed for the month of Ramadan. Built with **Streamlit**, this app provides real-time prayer timings, countdowns, and essential spiritual tools to help you stay organized during the holy month.



## 🚀 Features

* **📍 Precision Geolocation:** Uses browser-based GPS to determine your exact coordinates for accurate prayer times. Includes a manual fallback for older browsers or privacy-restricted environments.
* **⏱️ Live Countdown:** A dynamic, ticking engine that automatically calculates the time remaining until your next Iftar or Sahoor.
* **🌍 Global Accuracy:** Powered by the [Aladhan Prayer Times API](https://aladhan.com/prayer-times-api), supporting multiple calculation methods (ISNA, MWL, Umm Al-Qura, and more).
* **🛡️ Safety Buffer (Ehtiyat):** Customize your timing with a safety buffer (0-5 minutes) to ensure peace of mind.
* **📅 Monthly Timetable:** View your location's full Ramadan calendar at a glance.
* **💧 Hydration & Spiritual Tools:** * **Hydration Tracker:** Keep track of your 8-glass daily water goal.
    * **Digital Tasbeeh:** A persistent, click-to-count tool for your daily Dhikr.
    * **Daily Dua:** Quick reference for the Dua for breaking fast.

## 🛠️ Tech Stack

* **Framework:** [Streamlit](https://streamlit.io/)
* **APIs:** Aladhan Prayer Times API
* **Geolocation:** `streamlit-js-eval`, `Geopy`
* **Data Processing:** `pandas`, `requests`
* **Time Management:** `pytz`


## 📦 Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/your-username/iftar-sahoor-tracker.git](https://github.com/your-username/iftar-sahoor-tracker.git)
   cd iftar-sahoor-tracker



Install dependencies:

Bash
pip install -r requirements.txt
Run the application:

Bash
streamlit run app.py
☁️ Deployment
This application is optimized for Streamlit Community Cloud. To deploy:

Push your repository to GitHub.

Sign in to share.streamlit.io.

Select your repository and hit Deploy.

🛡️ Privacy
This app respects your privacy. Geolocation is requested only for calculating prayer timings and is not stored or shared with any third-party databases.

Built with care for the community.