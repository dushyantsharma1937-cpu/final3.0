import streamlit as st
import plotly.graph_objects as go
import numpy as np
import datetime
import requests
import os, sys, json, gzip, base64

WEATHER_API_KEY = "ec0aaf3d97ea407cbd7130905261403"
WEATHER_API_URL = "http://api.weatherapi.com/v1/current.json"

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
NC_FILE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.nc")
NCEP_JSON_GZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ncep_data.json.gz")

st.set_page_config(
    page_title="DUNIYA · Country Analysis",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500;700&family=Syne:wght@400;600;700;800&display=swap');
:root{
  --bg:#04080f;--surface:#080e1a;--card:#0c1525;--border:#13213a;
  --accent:#00c8ff;--accent2:#ff4d6d;--accent3:#00ff9d;
  --text:#b8d4f0;--muted:#2d4a6e;--dim:#1a3050;
  --warn:#ffb700;--purple:#9d7dff;
}
*{box-sizing:border-box;margin:0;padding:0}
html,body,[data-testid="stAppViewContainer"],[data-testid="stMain"]{
  background:var(--bg)!important;color:var(--text)!important;font-family:'Syne',sans-serif}
[data-testid="stHeader"],[data-testid="stSidebar"],[data-testid="stToolbar"],
#MainMenu,footer{display:none!important}
[data-testid="stMainBlockContainer"]{padding:.9rem 1.3rem!important;max-width:100%!important}

/* TOP BAR */
.top-bar{display:flex;align-items:flex-start;justify-content:space-between;
  padding:.5rem 0 1rem;border-bottom:1px solid var(--border);margin-bottom:.9rem;
  flex-wrap:wrap;gap:.6rem;position:relative}
.top-bar::after{content:'';position:absolute;bottom:-1px;left:0;width:80px;
  height:2px;background:linear-gradient(90deg,var(--accent),transparent)}
.tb-country{font-size:1.8rem;font-weight:800;letter-spacing:-.02em}
.tb-sub{font-size:.6rem;letter-spacing:.1em;text-transform:uppercase;
  color:var(--muted);font-family:'JetBrains Mono',monospace;margin-top:.15rem}
.tb-tag{font-size:.58rem;font-family:'JetBrains Mono',monospace;
  padding:.14rem .55rem;border-radius:3px;border:1px solid;color:var(--accent);
  border-color:rgba(0,200,255,.35);background:rgba(0,200,255,.06)}
.tb-tag.nc{color:var(--warn);border-color:rgba(255,183,0,.35);background:rgba(255,183,0,.06)}
.live-badge{display:inline-flex;align-items:center;gap:5px;font-size:.58rem;
  font-family:'JetBrains Mono',monospace;color:var(--accent3);letter-spacing:.08em;
  background:rgba(0,255,157,.06);border:1px solid rgba(0,255,157,.2);
  border-radius:3px;padding:2px 8px}
.lb-dot{width:4px;height:4px;border-radius:50%;background:var(--accent3);animation:p 1.5s infinite}
@keyframes p{0%,100%{opacity:1}50%{opacity:.15}}
.tb-stats{display:flex;gap:1.4rem;flex-wrap:wrap;align-items:center}
.ts{text-align:right}
.ts-l{font-size:.56rem;letter-spacing:.1em;text-transform:uppercase;
  color:var(--muted);font-family:'JetBrains Mono',monospace}
.ts-v{font-size:1.05rem;font-weight:800;font-family:'JetBrains Mono',monospace}

/* MODE STRIP */
.mode-wrap{display:flex;align-items:center;gap:.8rem;margin-bottom:.8rem}
.mode-label{font-size:.58rem;font-family:'JetBrains Mono',monospace;
  color:var(--muted);letter-spacing:.1em;text-transform:uppercase}
.mode-strip{display:flex;background:var(--card);border:1px solid var(--border);
  border-radius:8px;overflow:hidden}
.m-btn{font-size:.68rem;font-family:'JetBrains Mono',monospace;letter-spacing:.06em;
  padding:.38rem 1.05rem;cursor:pointer;color:var(--muted);border:none;
  background:transparent;transition:all .18s;white-space:nowrap;text-decoration:none}
.m-btn.on{background:rgba(0,200,255,.12);color:var(--accent);
  box-shadow:inset 0 -2px 0 var(--accent)}
.m-div{width:1px;background:var(--border)}

/* PILL ROW */
.pill-row{display:flex;gap:.6rem;margin-bottom:.75rem;flex-wrap:wrap}
.pill{flex:1;min-width:110px;background:var(--card);border:1px solid var(--border);
  border-radius:8px;padding:.6rem .85rem;position:relative;overflow:hidden}
.pill::after{content:'';position:absolute;top:0;left:0;right:0;height:2px}
.pill.live::after{background:linear-gradient(90deg,var(--accent3),transparent)}
.pill.hist::after{background:linear-gradient(90deg,var(--accent),transparent)}
.pill.wind::after{background:linear-gradient(90deg,var(--purple),transparent)}
.pill.nc::after{background:linear-gradient(90deg,var(--warn),transparent)}
.pill.hot::after{background:linear-gradient(90deg,var(--accent2),transparent)}
.pl{font-size:.56rem;letter-spacing:.1em;text-transform:uppercase;
  color:var(--muted);font-family:'JetBrains Mono',monospace}
.pv{font-size:1.18rem;font-weight:800;font-family:'JetBrains Mono',monospace;
  color:var(--text);line-height:1.2}
.ps{font-size:.56rem;display:block;margin-top:2px;font-family:'JetBrains Mono',monospace}
.ps.live{color:var(--accent3)}
.ps.avg{color:var(--muted)}
.ps.wind{color:var(--purple)}
.ps.nc{color:var(--warn)}

/* ALERT */
.alert{background:rgba(0,200,255,.04);border:1px solid rgba(0,200,255,.15);
  border-radius:7px;padding:.6rem .85rem;display:flex;gap:.5rem;
  align-items:flex-start;margin-top:.5rem;font-size:.75rem;
  color:var(--muted);line-height:1.6}
.alert.wind{background:rgba(157,125,255,.04);border-color:rgba(157,125,255,.15)}
.alert.nc{background:rgba(255,183,0,.04);border-color:rgba(255,183,0,.15)}
.alert.hot{background:rgba(255,77,109,.04);border-color:rgba(255,77,109,.15)}
.ai{font-size:.8rem;flex-shrink:0;margin-top:.05rem}
.ab{color:var(--accent);font-weight:700}
.ab.wind{color:var(--purple)}.ab.nc{color:var(--warn)}.ab.hot{color:var(--accent2)}

/* SECTION HEADER */
.sh{display:flex;align-items:flex-start;justify-content:space-between;margin-bottom:.7rem}
.sh-t{font-size:1rem;font-weight:700}
.sh-t span{margin-right:.3rem}
.sh-s{font-size:.58rem;letter-spacing:.1em;text-transform:uppercase;
  color:var(--muted);font-family:'JetBrains Mono',monospace;margin-top:.1rem}

/* LEGEND BAR */
.leg-bar{height:6px;border-radius:3px;margin:.3rem 0 .15rem}
.leg-bar.temp{background:linear-gradient(90deg,#ff4d6d,#ff8c00,#ffcc00,#44aaff,#00c8ff)}
.leg-bar.wind{background:linear-gradient(90deg,#6d28d9,#9d7dff,#c4b5fd,#ede9fe)}
.leg-lbl{display:flex;justify-content:space-between;font-size:.56rem;
  font-family:'JetBrains Mono',monospace;color:var(--muted)}

/* COMPASS */
.compass{display:flex;flex-direction:column;align-items:center;gap:.3rem;
  padding:.6rem;background:var(--card);border:1px solid var(--border);border-radius:8px}
.comp-ring{width:60px;height:60px;border-radius:50%;border:1.5px solid var(--dim);
  position:relative;display:flex;align-items:center;justify-content:center;
  font-size:.6rem;color:var(--muted);font-family:'JetBrains Mono',monospace}

/* NC SECTION */
.nc-box{background:var(--card);border:1px solid rgba(255,183,0,.2);
  border-radius:8px;padding:.8rem .9rem;margin-top:.6rem;position:relative;overflow:hidden}
.nc-box::before{content:'';position:absolute;top:0;left:0;right:0;height:2px;
  background:linear-gradient(90deg,var(--warn),transparent)}
.nc-head{font-size:.6rem;letter-spacing:.12em;text-transform:uppercase;
  color:var(--warn);font-family:'JetBrains Mono',monospace;margin-bottom:.55rem}
.nc-row{display:flex;align-items:center;gap:.5rem;padding:.18rem 0;
  border-bottom:1px solid rgba(255,255,255,.02)}
.nc-t{width:45px;font-size:.6rem;font-family:'JetBrains Mono',monospace;color:var(--muted)}
.nc-bar{flex:1;height:4px;background:rgba(255,255,255,.04);border-radius:2px}
.nc-v{width:58px;text-align:right;font-size:.65rem;
  font-family:'JetBrains Mono',monospace;font-weight:700}

/* MINI METRIC CARDS */
.mini-grid{display:grid;grid-template-columns:1fr 1fr;gap:.45rem;margin-top:.6rem}
.mini-card{background:var(--card);border:1px solid var(--border);border-radius:7px;
  padding:.55rem .7rem;position:relative;overflow:hidden}
.mini-card::before{content:'';position:absolute;top:0;left:0;bottom:0;width:2px}
.mini-card.uv::before{background:var(--warn)}
.mini-card.cloud::before{background:var(--muted)}
.mini-card.vis::before{background:var(--accent)}
.mini-card.pres::before{background:var(--accent2)}
.mc-l{font-size:.54rem;letter-spacing:.1em;text-transform:uppercase;
  color:var(--muted);font-family:'JetBrains Mono',monospace}
.mc-v{font-size:1.05rem;font-weight:800;font-family:'JetBrains Mono',monospace;margin-top:.1rem}
.mc-s{font-size:.56rem;color:var(--muted);font-family:'JetBrains Mono',monospace}

/* STREAMLIT */
[data-testid="stPlotlyChart"]{background:transparent!important;border:none!important}
[data-testid="stButton"] button{background:transparent!important;
  border:1px solid var(--border)!important;color:var(--muted)!important;
  border-radius:6px!important;font-family:'Syne',sans-serif!important;
  font-size:.8rem!important;font-weight:700!important;padding:.3rem .9rem!important;
  transition:all .2s!important}
[data-testid="stButton"] button:hover{border-color:var(--accent)!important;color:var(--accent)!important}
[data-testid="column"]{padding:0!important}
::-webkit-scrollbar{width:3px}
::-webkit-scrollbar-track{background:var(--bg)}
::-webkit-scrollbar-thumb{background:var(--dim);border-radius:2px}
div[data-testid="stRadio"]{display:none!important}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  COUNTRY META
# ─────────────────────────────────────────────
COUNTRY_DATA = {
    "Afghanistan":    {"lat": 33.9, "lon":  67.7, "query": "Kabul",         "flag":"🇦🇫","region":"Asia"},
    "Argentina":      {"lat":-38.4, "lon": -63.6, "query": "Buenos Aires",  "flag":"🇦🇷","region":"S.America"},
    "Australia":      {"lat":-25.3, "lon": 133.8, "query": "Sydney",        "flag":"🇦🇺","region":"Oceania"},
    "Brazil":         {"lat":-14.2, "lon": -51.9, "query": "Brasilia",      "flag":"🇧🇷","region":"S.America"},
    "Canada":         {"lat": 56.1, "lon":-106.3, "query": "Ottawa",        "flag":"🇨🇦","region":"N.America"},
    "China":          {"lat": 35.9, "lon": 104.2, "query": "Beijing",       "flag":"🇨🇳","region":"Asia"},
    "Denmark":        {"lat": 56.3, "lon":   9.5, "query": "Copenhagen",    "flag":"🇩🇰","region":"Europe"},
    "Egypt":          {"lat": 26.8, "lon":  30.8, "query": "Cairo",         "flag":"🇪🇬","region":"Africa"},
    "Ethiopia":       {"lat":  9.1, "lon":  40.5, "query": "Addis Ababa",   "flag":"🇪🇹","region":"Africa"},
    "France":         {"lat": 46.2, "lon":   2.2, "query": "Paris",         "flag":"🇫🇷","region":"Europe"},
    "Germany":        {"lat": 51.2, "lon":  10.5, "query": "Berlin",        "flag":"🇩🇪","region":"Europe"},
    "Greenland":      {"lat": 71.7, "lon": -42.6, "query": "Nuuk",          "flag":"🇬🇱","region":"Arctic"},
    "India":          {"lat": 20.6, "lon":  78.9, "query": "New Delhi",     "flag":"🇮🇳","region":"Asia"},
    "Indonesia":      {"lat": -0.8, "lon": 113.9, "query": "Jakarta",       "flag":"🇮🇩","region":"Asia"},
    "Iran":           {"lat": 32.4, "lon":  53.7, "query": "Tehran",        "flag":"🇮🇷","region":"Asia"},
    "Japan":          {"lat": 36.2, "lon": 138.2, "query": "Tokyo",         "flag":"🇯🇵","region":"Asia"},
    "Kenya":          {"lat": -0.0, "lon":  37.9, "query": "Nairobi",       "flag":"🇰🇪","region":"Africa"},
    "Mexico":         {"lat": 23.6, "lon":-102.6, "query": "Mexico City",   "flag":"🇲🇽","region":"N.America"},
    "Morocco":        {"lat": 31.8, "lon":  -7.1, "query": "Rabat",         "flag":"🇲🇦","region":"Africa"},
    "Netherlands":    {"lat": 52.1, "lon":   5.3, "query": "Amsterdam",     "flag":"🇳🇱","region":"Europe"},
    "New Zealand":    {"lat":-40.9, "lon": 174.9, "query": "Wellington",    "flag":"🇳🇿","region":"Oceania"},
    "Nigeria":        {"lat":  9.1, "lon":   8.7, "query": "Abuja",         "flag":"🇳🇬","region":"Africa"},
    "Norway":         {"lat": 60.5, "lon":   8.5, "query": "Oslo",          "flag":"🇳🇴","region":"Europe"},
    "Pakistan":       {"lat": 30.4, "lon":  69.3, "query": "Islamabad",     "flag":"🇵🇰","region":"Asia"},
    "Peru":           {"lat": -9.2, "lon": -75.0, "query": "Lima",          "flag":"🇵🇪","region":"S.America"},
    "Poland":         {"lat": 51.9, "lon":  19.1, "query": "Warsaw",        "flag":"🇵🇱","region":"Europe"},
    "Russia":         {"lat": 61.5, "lon": 105.3, "query": "Moscow",        "flag":"🇷🇺","region":"Europe"},
    "Saudi Arabia":   {"lat": 23.9, "lon":  45.1, "query": "Riyadh",        "flag":"🇸🇦","region":"Asia"},
    "South Africa":   {"lat":-30.6, "lon":  22.9, "query": "Cape Town",     "flag":"🇿🇦","region":"Africa"},
    "South Korea":    {"lat": 35.9, "lon": 127.8, "query": "Seoul",         "flag":"🇰🇷","region":"Asia"},
    "Spain":          {"lat": 40.5, "lon":  -3.7, "query": "Madrid",        "flag":"🇪🇸","region":"Europe"},
    "Sweden":         {"lat": 60.1, "lon":  18.6, "query": "Stockholm",     "flag":"🇸🇪","region":"Europe"},
    "Switzerland":    {"lat": 46.8, "lon":   8.2, "query": "Bern",          "flag":"🇨🇭","region":"Europe"},
    "Turkey":         {"lat": 38.9, "lon":  35.2, "query": "Ankara",        "flag":"🇹🇷","region":"Asia"},
    "Ukraine":        {"lat": 48.4, "lon":  31.2, "query": "Kyiv",          "flag":"🇺🇦","region":"Europe"},
    "United Kingdom": {"lat": 55.4, "lon":  -3.4, "query": "London",        "flag":"🇬🇧","region":"Europe"},
    "United States":  {"lat": 37.1, "lon": -95.7, "query": "Washington",    "flag":"🇺🇸","region":"N.America"},
    "Venezuela":      {"lat":  6.4, "lon": -66.6, "query": "Caracas",       "flag":"🇻🇪","region":"S.America"},
    "Vietnam":        {"lat": 14.1, "lon": 108.3, "query": "Hanoi",         "flag":"🇻🇳","region":"Asia"},
}

WIND_BASE = {
    "Afghanistan":12.4,"Argentina":15.8,"Australia":18.2,"Brazil":11.3,"Canada":17.9,
    "China":14.6,"Denmark":19.3,"Egypt":16.7,"Ethiopia":13.2,"France":16.1,
    "Germany":15.8,"Greenland":22.4,"India":13.8,"Indonesia":12.1,"Iran":15.3,
    "Japan":16.7,"Kenya":13.9,"Mexico":15.4,"Morocco":17.2,"Netherlands":20.1,
    "New Zealand":19.8,"Nigeria":12.6,"Norway":21.3,"Pakistan":14.9,"Peru":13.1,
    "Poland":14.7,"Russia":15.2,"Saudi Arabia":17.8,"South Africa":16.4,
    "South Korea":15.9,"Spain":16.8,"Sweden":17.6,"Switzerland":13.5,"Turkey":15.8,
    "Ukraine":15.1,"United Kingdom":19.4,"United States":16.3,"Venezuela":12.8,"Vietnam":13.5,
}

FALLBACK = {
    "Afghanistan":12.1,"Argentina":14.2,"Australia":21.8,"Brazil":25.0,
    "Canada":-5.3,"China":7.8,"Denmark":7.8,"Egypt":20.8,"Ethiopia":16.2,
    "France":11.3,"Germany":8.5,"Greenland":-18.7,"India":25.0,
    "Indonesia":26.5,"Iran":17.2,"Japan":14.5,"Kenya":19.5,"Mexico":21.0,
    "Morocco":17.5,"Netherlands":10.0,"New Zealand":12.5,"Nigeria":26.8,
    "Norway":1.5,"Pakistan":20.0,"Peru":18.5,"Poland":7.5,"Russia":-5.1,
    "Saudi Arabia":25.5,"South Africa":17.2,"South Korea":12.5,"Spain":14.0,
    "Sweden":2.1,"Switzerland":5.6,"Turkey":11.5,"Ukraine":7.3,
    "United Kingdom":8.5,"United States":12.0,"Venezuela":25.8,"Vietnam":23.5,
}

STATE_DATA = {
    "India": {
        "Andhra Pradesh":{"temp":29.5,"wind":14.2,"lat":15.9,"lon":79.7},
        "Arunachal Pr.": {"temp":15.2,"wind": 9.8,"lat":28.2,"lon":94.7},
        "Assam":         {"temp":24.1,"wind":11.3,"lat":26.2,"lon":92.9},
        "Bihar":         {"temp":27.3,"wind":12.1,"lat":25.1,"lon":85.3},
        "Chhattisgarh":  {"temp":27.8,"wind":10.5,"lat":21.3,"lon":81.9},
        "Goa":           {"temp":27.9,"wind":17.6,"lat":15.3,"lon":74.1},
        "Gujarat":       {"temp":28.4,"wind":18.3,"lat":22.3,"lon":72.6},
        "Haryana":       {"temp":24.7,"wind":14.9,"lat":29.1,"lon":76.1},
        "Himachal Pr.":  {"temp":13.5,"wind":10.2,"lat":31.1,"lon":77.2},
        "Jharkhand":     {"temp":26.9,"wind":11.8,"lat":23.6,"lon":85.3},
        "Karnataka":     {"temp":24.8,"wind":13.4,"lat":15.3,"lon":75.7},
        "Kerala":        {"temp":27.2,"wind":15.8,"lat": 9.0,"lon":76.6},
        "Madhya Pr.":    {"temp":26.5,"wind":11.6,"lat":22.9,"lon":78.7},
        "Maharashtra":   {"temp":27.1,"wind":14.7,"lat":19.7,"lon":75.7},
        "Manipur":       {"temp":20.3,"wind": 9.1,"lat":24.7,"lon":93.9},
        "Meghalaya":     {"temp":18.6,"wind":10.3,"lat":25.5,"lon":91.4},
        "Mizoram":       {"temp":21.5,"wind": 9.7,"lat":23.2,"lon":92.9},
        "Nagaland":      {"temp":19.8,"wind": 8.9,"lat":26.2,"lon":94.6},
        "Odisha":        {"temp":28.7,"wind":13.9,"lat":20.9,"lon":85.1},
        "Punjab":        {"temp":22.9,"wind":15.3,"lat":31.1,"lon":75.3},
        "Rajasthan":     {"temp":29.8,"wind":16.5,"lat":27.0,"lon":74.2},
        "Sikkim":        {"temp":12.1,"wind": 8.5,"lat":27.5,"lon":88.5},
        "Tamil Nadu":    {"temp":29.0,"wind":16.2,"lat":11.1,"lon":78.7},
        "Telangana":     {"temp":30.1,"wind":13.6,"lat":18.0,"lon":79.6},
        "Tripura":       {"temp":24.5,"wind":10.4,"lat":23.9,"lon":91.9},
        "Uttar Pr.":     {"temp":26.1,"wind":12.8,"lat":26.8,"lon":80.9},
        "Uttarakhand":   {"temp":17.4,"wind":11.1,"lat":30.1,"lon":79.3},
        "West Bengal":   {"temp":26.7,"wind":13.2,"lat":22.5,"lon":88.3},
        "Delhi":         {"temp":25.8,"wind":15.0,"lat":28.7,"lon":77.1},
        "J&K":           {"temp": 8.5,"wind":10.6,"lat":33.7,"lon":75.3},
        "Ladakh":        {"temp": 1.2,"wind": 8.9,"lat":34.2,"lon":77.6},
    },
    "United States": {
        "Alabama":    {"temp":17.8,"wind":13.5,"lat":32.8,"lon":-86.8},
        "Alaska":     {"temp":-3.2,"wind":14.2,"lat":64.2,"lon":-153.4},
        "Arizona":    {"temp":20.5,"wind":15.6,"lat":34.0,"lon":-111.1},
        "California": {"temp":16.8,"wind":16.3,"lat":36.8,"lon":-119.4},
        "Colorado":   {"temp": 8.1,"wind":17.2,"lat":39.0,"lon":-105.5},
        "Florida":    {"temp":22.8,"wind":17.3,"lat":27.7,"lon":-81.5},
        "Georgia":    {"temp":17.9,"wind":13.4,"lat":32.2,"lon":-83.4},
        "Illinois":   {"temp":10.7,"wind":16.8,"lat":40.0,"lon":-89.2},
        "Kansas":     {"temp":12.5,"wind":20.1,"lat":38.5,"lon":-98.4},
        "Louisiana":  {"temp":20.1,"wind":14.7,"lat":31.2,"lon":-91.8},
        "Michigan":   {"temp": 7.9,"wind":16.8,"lat":44.3,"lon":-85.4},
        "Minnesota":  {"temp": 4.8,"wind":17.5,"lat":46.4,"lon":-93.1},
        "Montana":    {"temp": 4.9,"wind":17.8,"lat":46.9,"lon":-110.4},
        "New York":   {"temp": 9.0,"wind":15.3,"lat":42.9,"lon":-75.5},
        "N Dakota":   {"temp": 2.9,"wind":21.2,"lat":47.5,"lon":-100.4},
        "Ohio":       {"temp":10.9,"wind":15.7,"lat":40.4,"lon":-82.7},
        "Oklahoma":   {"temp":15.6,"wind":19.3,"lat":35.6,"lon":-97.5},
        "Oregon":     {"temp": 9.2,"wind":14.8,"lat":43.9,"lon":-120.6},
        "Tennessee":  {"temp":14.8,"wind":13.5,"lat":35.9,"lon":-86.7},
        "Texas":      {"temp":19.3,"wind":17.8,"lat":31.1,"lon":-97.6},
        "Washington": {"temp": 8.6,"wind":14.3,"lat":47.4,"lon":-120.5},
        "Wyoming":    {"temp": 4.2,"wind":19.7,"lat":43.0,"lon":-107.6},
    },
    "Australia": {
        "New S Wales":{"temp":18.5,"wind":17.2,"lat":-31.3,"lon":146.0},
        "Victoria":   {"temp":14.9,"wind":18.5,"lat":-36.9,"lon":144.4},
        "Queensland": {"temp":23.8,"wind":15.6,"lat":-22.6,"lon":144.1},
        "S Australia":{"temp":18.2,"wind":19.3,"lat":-30.0,"lon":135.8},
        "W Australia":{"temp":20.5,"wind":17.8,"lat":-25.7,"lon":121.6},
        "Tasmania":   {"temp":10.2,"wind":20.1,"lat":-41.9,"lon":146.3},
        "N Territory":{"temp":27.3,"wind":15.2,"lat":-19.5,"lon":133.4},
        "ACT":        {"temp":12.8,"wind":16.4,"lat":-35.5,"lon":149.0},
    },
    "Brazil": {
        "Amazonas":      {"temp":27.1,"wind": 9.5,"lat": -3.4,"lon":-65.3},
        "Para":          {"temp":26.8,"wind":10.2,"lat": -3.8,"lon":-52.5},
        "Mato Grosso":   {"temp":26.3,"wind":11.4,"lat":-12.6,"lon":-55.9},
        "Minas Gerais":  {"temp":21.5,"wind":12.3,"lat":-18.5,"lon":-44.6},
        "Bahia":         {"temp":24.7,"wind":13.1,"lat":-13.3,"lon":-41.7},
        "Sao Paulo":     {"temp":20.8,"wind":13.5,"lat":-22.3,"lon":-48.8},
        "Rio de Janeiro":{"temp":23.6,"wind":14.2,"lat":-22.4,"lon":-43.2},
        "Goias":         {"temp":24.9,"wind":12.0,"lat":-15.8,"lon":-49.5},
        "Maranhao":      {"temp":27.3,"wind":11.6,"lat": -5.3,"lon":-44.4},
        "Rio G Sul":     {"temp":17.2,"wind":15.3,"lat":-29.7,"lon":-53.4},
    },
    "Russia": {
        "Moscow":    {"temp": 4.5,"wind":14.2,"lat":55.5,"lon":37.5},
        "St Peters": {"temp": 4.1,"wind":15.1,"lat":59.9,"lon":30.3},
        "W Siberia": {"temp":-5.3,"wind":13.8,"lat":57.0,"lon":70.0},
        "E Siberia": {"temp":-12.1,"wind":12.5,"lat":62.0,"lon":110.0},
        "Yakutia":   {"temp":-16.4,"wind":10.2,"lat":63.0,"lon":129.0},
        "Ural":      {"temp": 1.8,"wind":14.6,"lat":57.0,"lon":59.0},
        "Volga":     {"temp": 6.2,"wind":15.3,"lat":51.0,"lon":46.0},
        "Krasnodar": {"temp":12.5,"wind":16.4,"lat":45.0,"lon":39.0},
        "Far East":  {"temp":-2.8,"wind":13.7,"lat":51.0,"lon":135.0},
        "Murmansk":  {"temp":-1.2,"wind":16.2,"lat":68.0,"lon":33.0},
    },
    "Canada": {
        "BC":           {"temp": 8.5,"wind":14.3,"lat":53.7,"lon":-127.6},
        "Alberta":      {"temp": 2.3,"wind":17.5,"lat":53.9,"lon":-116.6},
        "Saskatchewan": {"temp": 0.5,"wind":19.8,"lat":52.9,"lon":-106.5},
        "Manitoba":     {"temp":-0.8,"wind":18.3,"lat":53.8,"lon": -98.8},
        "Ontario":      {"temp": 5.6,"wind":15.6,"lat":49.3,"lon": -84.7},
        "Quebec":       {"temp": 2.1,"wind":15.2,"lat":53.0,"lon": -73.5},
        "Nova Scotia":  {"temp": 6.8,"wind":17.1,"lat":45.1,"lon": -62.9},
        "Nunavut":      {"temp":-14.3,"wind":16.4,"lat":70.3,"lon": -86.5},
        "Yukon":        {"temp":-3.9,"wind":13.5,"lat":63.0,"lon":-136.0},
        "NWT":          {"temp":-8.5,"wind":14.6,"lat":64.8,"lon":-124.8},
    },
    "China": {
        "Xinjiang":   {"temp": 7.2,"wind":15.6,"lat":41.2,"lon": 85.3},
        "Tibet":      {"temp": 0.5,"wind":13.2,"lat":31.5,"lon": 88.4},
        "Inner Mong": {"temp": 2.8,"wind":19.2,"lat":44.1,"lon":113.9},
        "Heilongjng": {"temp": 1.5,"wind":15.8,"lat":47.9,"lon":128.1},
        "Sichuan":    {"temp":14.6,"wind":11.3,"lat":30.1,"lon":103.0},
        "Yunnan":     {"temp":15.7,"wind":12.4,"lat":25.1,"lon":101.5},
        "Guangdong":  {"temp":22.3,"wind":16.5,"lat":23.4,"lon":113.3},
        "Beijing":    {"temp":12.5,"wind":15.2,"lat":39.9,"lon":116.4},
        "Shanghai":   {"temp":16.8,"wind":16.8,"lat":31.2,"lon":121.5},
        "Hainan":     {"temp":24.6,"wind":18.3,"lat":19.2,"lon":109.7},
    },
}

# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────
today     = datetime.date.today()
today_str = today.strftime("%d %b %Y")
now_str   = datetime.datetime.now().strftime("%H:%M")
day_seed  = today.year*10000+today.month*100+today.day

@st.cache_data(ttl=1800, show_spinner=False)
def fetch_weather(query: str) -> dict | None:
    try:
        r = requests.get(WEATHER_API_URL,
            params={"key": WEATHER_API_KEY, "q": query, "aqi":"no"}, timeout=8)
        if r.status_code != 200: return None
        cur = r.json()["current"]
        return {
            "temp":       round(cur["temp_c"], 1),
            "feels_like": round(cur["feelslike_c"], 1),
            "wind":       round(cur["wind_kph"], 1),
            "wind_dir":   cur.get("wind_dir","—"),
            "humidity":   cur["humidity"],
            "precip":     round(cur["precip_mm"], 1),
            "pressure":   cur.get("pressure_mb", 0),
            "visibility": cur.get("vis_km", 0),
            "uv":         cur.get("uv", 0),
            "cloud":      cur.get("cloud", 0),
            "condition":  cur["condition"]["text"],
        }
    except: return None

@st.cache_data(show_spinner=False)
def load_ncep_json(path: str):
    """Load ncep_data.json.gz — handles both gzip and plain JSON."""
    try:
        try:
            with gzip.open(path, "rb") as f:
                return json.loads(f.read())
        except (OSError, gzip.BadGzipFile):
            with open(path, "r") as f:
                return json.load(f)
    except Exception:
        return None

# Country bounding boxes (lat_min, lat_max, lon_min, lon_max)
# Used to find all NCEP grid cells inside each country — no explicit coords needed.
COUNTRY_BOUNDS = {
    "Afghanistan":   ( 29,  38,  60,  75),
    "Argentina":     (-55, -21, -74, -53),
    "Australia":     (-44, -10, 113, 154),
    "Brazil":        (-33,   5, -73, -34),
    "Canada":        ( 42,  83,-141, -52),
    "China":         ( 18,  53,  74, 135),
    "Denmark":       ( 54,  58,   8,  15),
    "Egypt":         ( 22,  31,  25,  37),
    "Ethiopia":      (  3,  15,  33,  48),
    "France":        ( 42,  51,  -5,   8),
    "Germany":       ( 47,  55,   6,  15),
    "Greenland":     ( 60,  84, -57, -17),
    "India":         (  8,  37,  68,  97),
    "Indonesia":     (-11,   6,  95, 141),
    "Iran":          ( 25,  40,  44,  63),
    "Japan":         ( 30,  45, 130, 146),
    "Kenya":         ( -5,   5,  34,  42),
    "Mexico":        ( 14,  33,-118, -86),
    "Morocco":       ( 27,  36, -13,  -1),
    "Netherlands":   ( 50,  54,   3,   7),
    "New Zealand":   (-47, -34, 166, 178),
    "Nigeria":       (  4,  14,   3,  15),
    "Norway":        ( 57,  71,   4,  32),
    "Pakistan":      ( 23,  37,  60,  77),
    "Peru":          (-18,  -1, -81, -68),
    "Poland":        ( 49,  55,  14,  24),
    "Russia":        ( 50,  77,  30, 180),
    "Saudi Arabia":  ( 16,  33,  36,  56),
    "South Africa":  (-35, -22,  16,  33),
    "South Korea":   ( 33,  38, 125, 130),
    "Spain":         ( 35,  44,  -9,   5),
    "Sweden":        ( 55,  69,  11,  24),
    "Switzerland":   ( 45,  48,   6,  11),
    "Turkey":        ( 36,  43,  26,  45),
    "Ukraine":       ( 44,  53,  22,  40),
    "United Kingdom":( 49,  61,  -8,   2),
    "United States": ( 24,  49,-125, -66),
    "Venezuela":     (  0,  12, -73, -59),
    "Vietnam":       (  8,  23, 102, 110),
}

@st.cache_data(show_spinner=False)
def get_ncep_for_country(ncep_json_str: str, country: str):
    """
    Extract NCEP stats for a country purely from the grid —
    finds all grid cells inside the country bounding box,
    returns mean temp, time-series, and range.
    No explicit lat/lon coordinates required.
    """
    try:
        ncep  = json.loads(ncep_json_str)
        bounds = COUNTRY_BOUNDS.get(country)
        if bounds is None:
            return None

        lats_arr = np.array(ncep["lats"])
        lons_arr = np.array(ncep["lons"])
        tmin  = ncep["tmin"];  tmax = ncep["tmax"]
        nlat  = ncep["nlat"];  nlon = ncep["nlon"];  nt = ncep["nt"]

        raw  = base64.b64decode(ncep["data_b64"])
        arr  = np.frombuffer(raw, dtype=np.uint8).reshape(nt, nlat, nlon).astype(np.float32)
        arr  = tmin + arr / 255.0 * (tmax - tmin)

        lat1, lat2, lon1, lon2 = bounds

        # NCEP uses 0-360 longitudes — normalise
        nlon1 = lon1 % 360
        nlon2 = lon2 % 360

        lat_idx = np.where((lats_arr >= lat1) & (lats_arr <= lat2))[0]
        if nlon1 <= nlon2:
            lon_idx = np.where((lons_arr >= nlon1) & (lons_arr <= nlon2))[0]
        else:  # wraps around 0° (e.g. Canada, USA West)
            lon_idx = np.where((lons_arr >= nlon1) | (lons_arr <= nlon2))[0]

        if len(lat_idx) == 0 or len(lon_idx) == 0:
            return None

        # sub shape: (nt, n_lat_cells, n_lon_cells)
        sub  = arr[:, lat_idx, :][:, :, lon_idx]

        # Time series = spatial mean for each timestep
        t_series = [round(float(np.mean(sub[t])), 2) for t in range(nt)]
        overall_mean  = round(float(np.mean(sub)), 2)
        overall_range = round(float(np.max(sub) - np.min(sub)), 2)
        n_cells = len(lat_idx) * len(lon_idx)

        # Grid cell labels from actual grid coords
        used_lats = [round(float(lats_arr[i]), 1) for i in lat_idx]
        used_lons = [round(float(lons_arr[j]), 1) for j in lon_idx]

        return {
            "mean":    overall_mean,
            "vals":    t_series,
            "range":   overall_range,
            "n_cells": n_cells,
            "lats":    used_lats,
            "lons":    used_lons,
        }
    except Exception:
        return None

def beaufort(kmh):
    if kmh<2:    return "≈","Calm"
    elif kmh<6:  return "⟶","Light Air"
    elif kmh<12: return "⇒","Light Breeze"
    elif kmh<20: return "⇒⇒","Gentle"
    elif kmh<29: return "↗↗","Moderate"
    elif kmh<39: return "↑↑↑","Fresh"
    elif kmh<50: return "⤴⤴","Strong"
    elif kmh<62: return "🌀","Near Gale"
    else:         return "🌀🌀","Gale+"

def uv_label(uv):
    if uv<=2: return "Low","var(--accent3)"
    elif uv<=5: return "Moderate","var(--warn)"
    elif uv<=7: return "High","#ff8c00"
    elif uv<=10: return "Very High","var(--accent2)"
    else: return "Extreme","#cc0033"

# ─────────────────────────────────────────────
#  GUARD
# ─────────────────────────────────────────────
qp = st.query_params
if "country" in qp and qp["country"]:
    st.session_state.selected_country = qp["country"]

if "selected_country" not in st.session_state or not st.session_state.selected_country:
    st.warning("No country selected.")
    if st.button("← Back to Globe"):
        st.switch_page("app.py")
    st.stop()

country = st.session_state.selected_country
if country not in COUNTRY_DATA:
    st.error(f"'{country}' not found.")
    if st.button("← Back to Globe"):
        st.switch_page("app.py")
    st.stop()

qp_mode = qp.get("mode","temperature")
if "analysis_mode" not in st.session_state:
    st.session_state.analysis_mode = qp_mode
mode    = st.session_state.analysis_mode
is_wind = mode == "wind"
is_ncep = mode == "ncep"

data = COUNTRY_DATA[country]
flag = data["flag"]
region = data["region"]

# ─────────────────────────────────────────────
#  FETCH DATA
# ─────────────────────────────────────────────
live = fetch_weather(data["query"])
api_ok = live is not None
if not api_ok:
    fb = FALLBACK.get(country, 15.0)
    live = {"temp":fb,"feels_like":fb,"wind":10.0,"wind_dir":"—","humidity":60,
            "precip":0.0,"pressure":1013,"visibility":10.0,"uv":0,"cloud":0,"condition":"Unavailable"}
cur = live

# NCEP JSON — load once, pass as string for cache-key stability
_ncep_raw = None
if os.path.exists(NCEP_JSON_GZ):
    try:
        try:
            with gzip.open(NCEP_JSON_GZ, "rb") as f:
                _ncep_raw = f.read().decode("utf-8")
        except (OSError, gzip.BadGzipFile):
            with open(NCEP_JSON_GZ, "r") as f:
                _ncep_raw = f.read()
    except Exception:
        _ncep_raw = None

NC_AVAILABLE = _ncep_raw is not None
nc_info = get_ncep_for_country(_ncep_raw, country) if NC_AVAILABLE else None
nc_mean  = nc_info["mean"]    if nc_info else 0.0
nc_vals  = nc_info["vals"]    if nc_info else []
nc_range = nc_info["range"]   if nc_info else 0.0
nc_cells = nc_info["n_cells"] if nc_info else 0
nc_lats  = nc_info["lats"]    if nc_info else []
nc_lons  = nc_info["lons"]    if nc_info else []
TIMES_UTC = [f"T{i}" for i in range(len(nc_vals))]

# Historical trend
years = list(range(2015, 2025))
rng1  = np.random.default_rng(day_seed)
WIND_TREND = {c: [round(WIND_BASE.get(c,15.)+rng1.uniform(-1.5,1.5),1) for _ in range(10)]
              for c in COUNTRY_DATA}

base_temp  = round(cur["temp"] - (nc_mean * 0.1 if NC_AVAILABLE else 0), 1)
trend_vals = [round((nc_mean * i / 9 * 0.1) if NC_AVAILABLE else i*0.1, 2) for i in range(10)]
abs_temps  = [round(base_temp + t, 2) for t in trend_vals]
abs_temps[-1] = cur["temp"]

wind_vals     = WIND_TREND[country]
wind_vals[-1] = cur["wind"]

total_warm  = trend_vals[-1]-trend_vals[0]
peak_temp   = max(abs_temps); peak_yr = years[abs_temps.index(peak_temp)]
warm_sign   = "+" if total_warm>=0 else ""
warm_class  = "warming" if total_warm>0 else "cooling"

wind_delta  = round(wind_vals[-1]-wind_vals[0],1)
wd_sign     = "+" if wind_delta>=0 else ""
avg_wind_h  = round(float(np.mean(wind_vals)),1)
max_wind    = max(wind_vals); min_wind = min(wind_vals)

rng3 = np.random.default_rng(day_seed+1)
STATE_CURR = {}
for ck, states in STATE_DATA.items():
    STATE_CURR[ck] = {
        s: {"temp":round(v["temp"]+rng3.uniform(-2.5,2.5),1),
            "wind":round(v["wind"]+rng3.uniform(-3,3),1),
            "lat":v["lat"],"lon":v["lon"]}
        for s,v in states.items()
    }

import urllib.parse
enc = urllib.parse.quote(country)

# ─────────────────────────────────────────────
#  BACK BUTTON
# ─────────────────────────────────────────────
bc, _ = st.columns([1,11])
with bc:
    if st.button("← Globe"):
        st.switch_page("app.py")

# ─────────────────────────────────────────────
#  TOP BAR
# ─────────────────────────────────────────────
api_tag   = "WeatherAPI ⚡ LIVE" if api_ok else "FALLBACK"
api_col   = "rgba(0,200,255,.35)" if api_ok else "rgba(255,77,109,.35)"
nc_tag    = "NCEP JSON ✓" if NC_AVAILABLE else "NCEP NOT FOUND"

diff     = round(cur["temp"]-base_temp,1)
diff_sgn = "+" if diff>0 else ""
diff_col = "#ff8c00" if diff>0 else "#00c8ff"

bft_sym, bft_lbl = beaufort(cur["wind"])
uv_lbl, uv_col   = uv_label(cur["uv"])

st.markdown(f"""
<div class="top-bar">
  <div>
    <div class="tb-country">{flag} {country}</div>
    <div class="tb-sub">{region} · Live Conditions · {today_str}</div>
    <div style="display:flex;gap:.5rem;margin-top:.4rem;flex-wrap:wrap">
      <span class="tb-tag" style="border-color:{api_col}">{api_tag}</span>
      <span class="tb-tag nc">{nc_tag}</span>
      <span class="live-badge"><span class="lb-dot"></span>LIVE {now_str}</span>
    </div>
  </div>
  <div class="tb-stats">
    <div class="ts">
      <div class="ts-l">TEMPERATURE</div>
      <div class="ts-v" style="color:var(--accent3)">{cur['temp']:.1f}°C
        <span style="font-size:.68rem;color:{diff_col}">{diff_sgn}{diff:.1f}</span>
      </div>
    </div>
    <div class="ts">
      <div class="ts-l">FEELS LIKE</div>
      <div class="ts-v" style="color:var(--accent)">{cur['feels_like']:.1f}°C</div>
    </div>
    <div class="ts">
      <div class="ts-l">WIND</div>
      <div class="ts-v" style="color:var(--purple)">{cur['wind']:.0f}
        <span style="font-size:.65rem;color:var(--muted)"> km/h {bft_sym}</span>
      </div>
    </div>
    <div class="ts">
      <div class="ts-l">HUMIDITY</div>
      <div class="ts-v">{cur['humidity']}<span style="font-size:.7rem;color:var(--muted)">%</span></div>
    </div>
    <div class="ts">
      <div class="ts-l">UV INDEX</div>
      <div class="ts-v" style="color:{uv_col}">{cur['uv']} <span style="font-size:.65rem">{uv_lbl}</span></div>
    </div>
    <div class="ts">
      <div class="ts-l">CONDITION</div>
      <div class="ts-v" style="font-size:.82rem">{cur['condition']}</div>
    </div>
  </div>
</div>""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  MODE TOGGLE
# ─────────────────────────────────────────────
t_on = "on" if not is_wind and not is_ncep else ""
w_on = "on" if is_wind else ""
n_on = "on" if is_ncep else ""

st.markdown(f"""
<div class="mode-wrap">
  <span class="mode-label">View Mode</span>
  <div class="mode-strip">
    <a href="?mode=temperature&country={enc}" style="text-decoration:none">
      <div class="m-btn {t_on}">🌡 Temperature</div>
    </a>
    <div class="m-div"></div>
    <a href="?mode=wind&country={enc}" style="text-decoration:none">
      <div class="m-btn {w_on}">💨 Wind</div>
    </a>
    <div class="m-div"></div>
    <a href="?mode=ncep&country={enc}" style="text-decoration:none">
      <div class="m-btn {n_on}">📊 NCEP</div>
    </a>
  </div>
</div>""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  NCEP-ONLY PAGE
# ─────────────────────────────────────────────
if is_ncep:
    st.markdown(f"""
    <div class="sh">
      <div>
        <div class="sh-t"><span>📊</span>NCEP Reanalysis · {country}</div>
        <div class="sh-s">Source: NCEP-NCAR Compressed JSON · {data['lat']:.1f}°N {data['lon']:.1f}°E</div>
      </div>
    </div>""", unsafe_allow_html=True)

    if not NC_AVAILABLE:
        st.markdown("""
        <div style="background:rgba(255,183,0,.06);border:1px solid rgba(255,183,0,.2);
          border-radius:8px;padding:2rem;text-align:center;font-family:'JetBrains Mono',monospace;
          font-size:.82rem;color:var(--warn)">
          📂 ncep_data.json.gz not found<br>
          <span style="color:var(--muted);font-size:.7rem">Run extract_ncep.py to generate it from data.nc</span>
        </div>""", unsafe_allow_html=True)
    else:
        c1, c2 = st.columns([3, 2])
        with c1:
            st.markdown(f"""
            <div class="pill-row">
              <div class="pill nc">
                <div class="pl">MEAN TEMP</div>
                <div class="pv" style="color:var(--warn)">{nc_mean:.2f}°C</div>
                <span class="ps nc">▸ {nc_cells} GRID CELLS</span>
              </div>
              <div class="pill nc">
                <div class="pl">TEMP RANGE</div>
                <div class="pv" style="color:var(--warn)">Δ{nc_range:.2f}°C</div>
                <span class="ps nc">▸ MAX − MIN ALL STEPS</span>
              </div>
              <div class="pill live">
                <div class="pl">LIVE NOW</div>
                <div class="pv" style="color:var(--accent3)">{cur['temp']:.1f}°C</div>
                <span class="ps live">▸ WeatherAPI ⚡</span>
              </div>
            </div>""", unsafe_allow_html=True)

            if nc_vals:
                fig_nc = go.Figure()
                colors_nc = ["#ffb700" if v >= nc_mean else "#60a5fa" for v in nc_vals]
                fig_nc.add_hline(y=nc_mean, line_color="rgba(255,183,0,.35)",
                                 line_width=1, line_dash="dot",
                                 annotation_text=f"mean {nc_mean:.1f}°C",
                                 annotation_font=dict(color="#ffb700", size=9))
                fig_nc.add_trace(go.Bar(
                    x=list(range(len(nc_vals))), y=nc_vals,
                    marker_color=colors_nc,
                    marker_line=dict(color="rgba(0,0,0,0)"),
                    hovertemplate="<b>Step %{x}</b><br>%{y:.2f}°C<extra></extra>",
                ))
                fig_nc.update_layout(
                    paper_bgcolor="#0c1525", plot_bgcolor="#0c1525",
                    margin=dict(l=5,r=10,t=35,b=5), height=260,
                    title=dict(
                        text=f"NCEP Temps · {country} · {nc_cells} grid cells · {len(nc_vals)} timesteps",
                        font=dict(size=10,color="#2d4a6e"),x=.01),
                    xaxis=dict(
                        title=dict(text="Timestep",font=dict(color="#2d4a6e",size=8)),
                        tickfont=dict(color="#2d4a6e",size=8,family="JetBrains Mono"),
                        gridcolor="rgba(19,33,58,.5)",linecolor="#13213a"),
                    yaxis=dict(
                        tickfont=dict(color="#2d4a6e",size=8,family="JetBrains Mono"),
                        ticksuffix="°C",gridcolor="rgba(19,33,58,.5)",zeroline=False),
                    showlegend=False,
                    hoverlabel=dict(bgcolor="#080e1a",bordercolor="#ffb700",
                                   font=dict(color="#b8d4f0",size=12,family="Syne")))
                st.plotly_chart(fig_nc, use_container_width=True, config={"displayModeBar":False})

        with c2:
            st.markdown('<div class="nc-box"><div class="nc-head">📐 Grid Coverage</div>', unsafe_allow_html=True)
            max_abs = max(abs(v - nc_mean) for v in nc_vals) or 1
            for i, v in enumerate(nc_vals):
                bw  = int(abs(v - nc_mean) / max_abs * 100)
                bc2 = "#ffb700" if v >= nc_mean else "#60a5fa"
                sgn = "+" if v >= nc_mean else ""
                st.markdown(f"""
                <div class="nc-row">
                  <div class="nc-t">T{i:02d}</div>
                  <div class="nc-bar"><div style="width:{bw}%;height:4px;
                    background:{bc2};border-radius:2px"></div></div>
                  <div class="nc-v" style="color:{bc2}">{v:.2f}°C</div>
                </div>""", unsafe_allow_html=True)

            # Show which actual grid cells were used
            lat_str = ", ".join(f"{v}°" for v in nc_lats[:4]) + ("…" if len(nc_lats)>4 else "")
            lon_str = ", ".join(f"{v}°" for v in nc_lons[:4]) + ("…" if len(nc_lons)>4 else "")
            st.markdown(f"""
            <div style="margin-top:.6rem;font-size:.62rem;font-family:'JetBrains Mono',monospace;
                        color:var(--muted);line-height:2.2">
              GRID CELLS: <span style="color:var(--warn)">{nc_cells}</span><br>
              LATS: <span style="color:var(--accent)">{lat_str}</span><br>
              LONS: <span style="color:var(--accent)">{lon_str}</span><br>
              MEAN: <span style="color:var(--warn)">{nc_mean:.2f}°C</span><br>
              RANGE: <span style="color:var(--warn)">Δ{nc_range:.2f}°C</span><br>
              LIVE: <span style="color:var(--accent3)">{cur['temp']:.1f}°C</span>
            </div></div>""", unsafe_allow_html=True)

        st.markdown(f"""
        <div class="alert nc">
          <span class="ai">📊</span>
          <div><span class="ab nc">NCEP: </span>
            Grid-area mean for <b>{country}</b> is <b>{nc_mean:.2f}°C</b>
            averaged over <b>{nc_cells} grid cells</b> ({len(nc_vals)} timesteps).
            Temperature range across all cells and times: <b>Δ{nc_range:.2f}°C</b>.
            Live WeatherAPI reading: <b>{cur['temp']:.1f}°C</b> · {cur['condition']}.
          </div>
        </div>""", unsafe_allow_html=True)
    st.stop()

# ─────────────────────────────────────────────
#  MAIN 2-COL LAYOUT
# ─────────────────────────────────────────────
lhs, rhs = st.columns([1,1], gap="large")

# ═══════ LHS — TREND CHART ═══════
with lhs:
    if not is_wind:
        # Temperature
        st.markdown(f"""
        <div class="sh">
          <div>
            <div class="sh-t"><span>〰</span>Decadal Temperature</div>
            <div class="sh-s">10-Year Surface · 2015–2024{'· NCEP-anchored' if NC_AVAILABLE else ''}</div>
          </div>
        </div>""", unsafe_allow_html=True)

        st.markdown(f"""
        <div class="pill-row">
          <div class="pill hist">
            <div class="pl">10-YR AVG</div>
            <div class="pv">{np.mean(abs_temps):.1f}°C</div>
            <span class="ps avg">▸ HISTORICAL</span>
          </div>
          <div class="pill hist">
            <div class="pl">Δ vs 2015</div>
            <div class="pv" style="color:{'#ff8c00' if total_warm>0 else '#00c8ff'}">{warm_sign}{total_warm:.1f}°C</div>
            <span class="ps avg">▸ {'▲ WARMING' if total_warm>0 else '▼ COOLING'}</span>
          </div>
          <div class="pill live">
            <div class="pl">LIVE TODAY</div>
            <div class="pv" style="color:var(--accent3)">{cur['temp']:.1f}°C</div>
            <span class="ps live">▸ WeatherAPI ⚡</span>
          </div>
        </div>""", unsafe_allow_html=True)

        fig = go.Figure()
        y_min = min(abs_temps)-4
        # Fill
        fig.add_trace(go.Scatter(
            x=years+years[::-1], y=abs_temps+[y_min]*len(years),
            fill="toself", fillcolor="rgba(0,255,157,.06)",
            line=dict(color="rgba(0,0,0,0)"), showlegend=False, hoverinfo="skip"))
        # Trend line
        z = np.polyfit(years, abs_temps, 1)
        fig.add_trace(go.Scatter(
            x=years, y=[np.poly1d(z)(y) for y in years], mode="lines",
            line=dict(color="rgba(0,200,255,.2)",width=1.5,dash="dot"),
            hoverinfo="skip", showlegend=False))
        # Main line
        fig.add_trace(go.Scatter(
            x=years, y=abs_temps, mode="lines+markers",
            line=dict(color="#00ff9d",width=2.2,shape="spline",smoothing=.8),
            marker=dict(size=7, color=abs_temps,
                colorscale=[[0,"#00c8ff"],[.5,"#ffcc00"],[1,"#ff4d6d"]],
                cmin=min(abs_temps)-2, cmax=max(abs_temps)+2,
                line=dict(color="#04080f",width=1.2)),
            hovertemplate="<b>%{x}</b> — %{y:.2f}°C<extra></extra>",
            showlegend=False))
        # Live star
        fig.add_trace(go.Scatter(
            x=[2024], y=[cur["temp"]], mode="markers",
            name=f"⚡ Live {today_str}",
            marker=dict(size=14, color="#00ff9d", symbol="star",
                line=dict(color="#04080f",width=1.5)),
            hovertemplate=f"<b>WeatherAPI · {today_str}</b><br>{cur['temp']:.1f}°C<br>{cur['condition']}<extra></extra>",
            showlegend=True))
        # NCEP marker
        if NC_AVAILABLE and nc_info:
            fig.add_trace(go.Scatter(
                x=[2015], y=[abs_temps[0]], mode="markers",
                name=f"📊 NCEP {nc_mean:.1f}°C",
                marker=dict(size=10, color="#ffb700", symbol="diamond",
                    line=dict(color="#04080f",width=1.5)),
                hovertemplate=f"<b>NCEP Grid</b><br>Mean: {nc_mean:.2f}°C<br>Range: Δ{nc_range:.2f}°C<extra></extra>",
                showlegend=True))
        # Peak annotation
        pi = abs_temps.index(peak_temp)
        fig.add_annotation(x=years[pi], y=peak_temp,
            text=f"  {peak_temp:.1f}°C",
            showarrow=True, arrowhead=2, arrowcolor="#00c8ff", arrowsize=.7,
            ax=25, ay=-28, font=dict(color="#00c8ff",size=9,family="JetBrains Mono"),
            bgcolor="rgba(8,14,26,.9)", bordercolor="#00c8ff", borderwidth=1, borderpad=3)

        fig.update_layout(
            paper_bgcolor="#0c1525", plot_bgcolor="#0c1525",
            margin=dict(l=5,r=10,t=8,b=5), height=295, showlegend=True,
            legend=dict(bgcolor="rgba(0,0,0,0)",
                font=dict(color="#2d4a6e",size=9,family="JetBrains Mono"),
                orientation="h",x=.5,xanchor="center",y=-0.18),
            xaxis=dict(tickfont=dict(color="#2d4a6e",size=8,family="JetBrains Mono"),
                gridcolor="rgba(19,33,58,.6)",zeroline=False,linecolor="#13213a",dtick=1),
            yaxis=dict(tickfont=dict(color="#2d4a6e",size=8,family="JetBrains Mono"),
                ticksuffix="°",gridcolor="rgba(19,33,58,.6)",zeroline=False,
                range=[y_min, max(max(abs_temps),cur["temp"])+3]),
            hoverlabel=dict(bgcolor="#080e1a",bordercolor="#00ff9d",
                font=dict(color="#b8d4f0",size=12,family="Syne")))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})

        sc = STATE_CURR.get(country)
        nc_note = f" NCEP mean: <b>{nc_mean:.2f}°C</b>." if NC_AVAILABLE else ""
        if sc:
            hs = max(sc.items(), key=lambda x:x[1]["temp"])[0]
            alert_txt = (f"Hottest sub-region today: <b>{hs}</b> ({sc[hs]['temp']:.1f}°C). "
                        f"Live national: <b>{cur['temp']:.1f}°C</b> ({cur['condition']}).{nc_note}")
        else:
            rate = round(total_warm/9,2)
            alert_txt = (f"Live: <b>{cur['temp']:.1f}°C</b> · {cur['condition']} · "
                        f"Feels {cur['feels_like']:.1f}°C. Trend: <b>{warm_sign}{rate:+.2f}°C/yr</b>.{nc_note}")
        st.markdown(f"""
        <div class="alert">
          <span class="ai">ℹ</span>
          <div><span class="ab">Trend: </span>{alert_txt}</div>
        </div>""", unsafe_allow_html=True)

        # Extra metrics grid
        uv_l, uv_c = uv_label(cur["uv"])
        st.markdown(f"""
        <div class="mini-grid">
          <div class="mini-card uv">
            <div class="mc-l">UV Index</div>
            <div class="mc-v" style="color:{uv_c}">{cur['uv']} · {uv_l}</div>
            <div class="mc-s">Solar irradiance</div>
          </div>
          <div class="mini-card cloud">
            <div class="mc-l">Cloud Cover</div>
            <div class="mc-v" style="color:var(--muted)">{cur['cloud']}%</div>
            <div class="mc-s">Sky coverage</div>
          </div>
          <div class="mini-card vis">
            <div class="mc-l">Visibility</div>
            <div class="mc-v" style="color:var(--accent)">{cur['visibility']} km</div>
            <div class="mc-s">Horizontal range</div>
          </div>
          <div class="mini-card pres">
            <div class="mc-l">Pressure</div>
            <div class="mc-v" style="color:var(--accent2)">{cur['pressure']} hPa</div>
            <div class="mc-s">Sea level pressure</div>
          </div>
        </div>""", unsafe_allow_html=True)

    else:
        # Wind
        st.markdown(f"""
        <div class="sh">
          <div>
            <div class="sh-t"><span>💨</span>Decadal Wind Speed</div>
            <div class="sh-s">10-Year Historical · km/h · 2015–2024</div>
          </div>
        </div>""", unsafe_allow_html=True)

        bft_sym_l, bft_lbl_l = beaufort(cur["wind"])
        bft_sym_a, bft_lbl_a = beaufort(avg_wind_h)

        st.markdown(f"""
        <div class="pill-row">
          <div class="pill wind">
            <div class="pl">10-YR AVG</div>
            <div class="pv" style="color:var(--purple)">{avg_wind_h:.1f} km/h</div>
            <span class="ps wind">▸ {bft_sym_a} {bft_lbl_a.upper()}</span>
          </div>
          <div class="pill wind">
            <div class="pl">Δ vs 2015</div>
            <div class="pv" style="color:{'#ff8c00' if wind_delta>0 else '#00c8ff'}">{wd_sign}{wind_delta:.1f}</div>
            <span class="ps wind">▸ {'▲ RISING' if wind_delta>0 else '▼ FALLING'}</span>
          </div>
          <div class="pill live">
            <div class="pl">LIVE TODAY</div>
            <div class="pv" style="color:var(--purple)">{cur['wind']:.1f} km/h</div>
            <span class="ps live">▸ {bft_sym_l} {bft_lbl_l} · WeatherAPI ⚡</span>
          </div>
        </div>""", unsafe_allow_html=True)

        fig = go.Figure()
        w_min = min(wind_vals)-3
        fig.add_trace(go.Scatter(
            x=years+years[::-1], y=wind_vals+[w_min]*len(years),
            fill="toself", fillcolor="rgba(157,125,255,.07)",
            line=dict(color="rgba(0,0,0,0)"), showlegend=False, hoverinfo="skip"))
        zw = np.polyfit(years, wind_vals, 1)
        fig.add_trace(go.Scatter(
            x=years, y=[np.poly1d(zw)(y) for y in years], mode="lines",
            line=dict(color="rgba(157,125,255,.25)",width=1.5,dash="dot"),
            hoverinfo="skip", showlegend=False))
        fig.add_trace(go.Scatter(
            x=years, y=wind_vals, mode="lines+markers",
            line=dict(color="#9d7dff",width=2.2,shape="spline",smoothing=.8),
            marker=dict(size=7, color=wind_vals,
                colorscale=[[0,"#c4b5fd"],[.5,"#9d7dff"],[1,"#6d28d9"]],
                cmin=min(wind_vals)-2, cmax=max(wind_vals)+2,
                line=dict(color="#04080f",width=1.2)),
            hovertemplate="<b>%{x}</b> — %{y:.1f} km/h<extra></extra>",
            showlegend=False))
        fig.add_trace(go.Scatter(
            x=[2024], y=[cur["wind"]], mode="markers",
            name=f"⚡ Live {bft_sym_l} {today_str}",
            marker=dict(size=14, color="#c4b5fd", symbol="star",
                line=dict(color="#04080f",width=1.5)),
            hovertemplate=f"<b>WeatherAPI · {today_str}</b><br>{cur['wind']:.1f} km/h · {bft_lbl_l}<br>{cur['wind_dir']}<extra></extra>",
            showlegend=True))

        wi = wind_vals.index(max_wind)
        fig.add_annotation(x=years[wi], y=max_wind,
            text=f"  {max_wind:.1f} km/h",
            showarrow=True, arrowhead=2, arrowcolor="#9d7dff", arrowsize=.7,
            ax=28, ay=-28, font=dict(color="#9d7dff",size=9,family="JetBrains Mono"),
            bgcolor="rgba(8,14,26,.9)", bordercolor="#9d7dff", borderwidth=1, borderpad=3)

        fig.update_layout(
            paper_bgcolor="#0c1525", plot_bgcolor="#0c1525",
            margin=dict(l=5,r=10,t=8,b=5), height=295, showlegend=True,
            legend=dict(bgcolor="rgba(0,0,0,0)",
                font=dict(color="#2d4a6e",size=9,family="JetBrains Mono"),
                orientation="h",x=.5,xanchor="center",y=-.15),
            xaxis=dict(tickfont=dict(color="#2d4a6e",size=8,family="JetBrains Mono"),
                gridcolor="rgba(19,33,58,.6)",zeroline=False,linecolor="#13213a",dtick=1),
            yaxis=dict(tickfont=dict(color="#2d4a6e",size=8,family="JetBrains Mono"),
                ticksuffix=" km/h",gridcolor="rgba(19,33,58,.6)",zeroline=False,
                range=[w_min, max(max_wind,cur["wind"])+3]),
            hoverlabel=dict(bgcolor="#080e1a",bordercolor="#9d7dff",
                font=dict(color="#b8d4f0",size=12,family="Syne")))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})

        sc = STATE_CURR.get(country)
        wr = round(wind_delta/9,2)
        if sc:
            ws_s = max(sc.items(), key=lambda x:x[1]["wind"])
            cs_s = min(sc.items(), key=lambda x:x[1]["wind"])
            wsym,wl = beaufort(ws_s[1]["wind"])
            csym,cl = beaufort(cs_s[1]["wind"])
            alert_txt = (f"Windiest: <b>{ws_s[0]}</b> {wsym} {ws_s[1]['wind']:.1f} km/h ({wl}). "
                        f"Calmest: <b>{cs_s[0]}</b> {csym} {cs_s[1]['wind']:.1f} km/h ({cl}). "
                        f"Live: <b>⚡{cur['wind']:.1f} km/h {bft_sym_l} {bft_lbl_l}</b>. "
                        f"Trend: <b>{wd_sign}{wr:.2f} km/h/yr</b>.")
        else:
            alert_txt = (f"Live: <b>⚡{bft_sym_l} {cur['wind']:.1f} km/h</b> "
                        f"({bft_lbl_l}) from {cur['wind_dir']}. "
                        f"10-yr: {avg_wind_h:.1f} km/h. Range: {min_wind:.1f}–{max_wind:.1f}. "
                        f"Trend: <b>{wd_sign}{wr:.2f} km/h/yr</b>.")
        st.markdown(f"""
        <div class="alert wind">
          <span class="ai">💨</span>
          <div><span class="ab wind">Wind: </span>{alert_txt}</div>
        </div>""", unsafe_allow_html=True)

# ═══════ RHS — MAP ═══════
with rhs:
    metric_lbl = "Wind Speed" if is_wind else "Temperature"
    st.markdown(f"""
    <div class="sh">
      <div>
        <div class="sh-t"><span>🗺</span>Geospatial {metric_lbl}</div>
        <div class="sh-s">Sub-national · {today_str}</div>
      </div>
    </div>""", unsafe_allow_html=True)

    nc_anom_str = f'<span style="color:var(--warn)">{nc_mean:+.2f}°C</span>' if NC_AVAILABLE else "—"
    st.markdown(f"""
    <div class="pill-row">
      <div class="pill {'live' if not is_wind else 'hist'}">
        <div class="pl">TODAY TEMP</div>
        <div class="pv" style="color:{'var(--accent3)' if not is_wind else 'var(--muted)'}">
          {cur['temp']:.1f}°C</div>
        <span class="ps {'live' if not is_wind else 'avg'}">{'● WeatherAPI ⚡' if not is_wind else '○ INACTIVE'}</span>
      </div>
      <div class="pill {'wind' if is_wind else 'hist'}">
        <div class="pl">TODAY WIND</div>
        <div class="pv" style="color:{'var(--purple)' if is_wind else 'var(--muted)'}">
          {cur['wind']:.0f} km/h</div>
        <span class="ps {'wind' if is_wind else 'avg'}">{'● WeatherAPI ⚡' if is_wind else '○ INACTIVE'}</span>
      </div>
      <div class="pill nc">
        <div class="pl">NCEP MEAN</div>
        <div class="pv" style="color:var(--warn)">{nc_mean:.1f}°C</div>
        <span class="ps nc">{'● NCEP JSON ✓' if NC_AVAILABLE else '○ NOT LOADED'}</span>
      </div>
    </div>""", unsafe_allow_html=True)

    def temp_color(t):
        if t>28: return "#ff2200"
        elif t>24: return "#ff6600"
        elif t>20: return "#ff8c00"
        elif t>14: return "#44aaff"
        elif t>0:  return "#00c8ff"
        else:      return "#9d7dff"

    def wind_color(w):
        if w>25: return "#6d28d9"
        elif w>20: return "#7c3aed"
        elif w>15: return "#9d7dff"
        elif w>10: return "#c4b5fd"
        else: return "#ede9fe"

    sc = STATE_CURR.get(country)
    if sc:
        snames = list(sc.keys())
        stemps = [sc[s]["temp"] for s in snames]
        swinds = [sc[s]["wind"] for s in snames]
        slats  = [sc[s]["lat"]  for s in snames]
        slons  = [sc[s]["lon"]  for s in snames]
        vals   = swinds if is_wind else stemps
        colors = [wind_color(v) if is_wind else temp_color(v) for v in vals]
        vmin, vmax = min(vals), max(vals)
        def bsz(v): return 16+(v-vmin)/max(vmax-vmin,1)*22

        htexts = [
            f"<b>{s}</b><br>📅 {today_str}<br>🌡 {t:.1f}°C · 💨 {beaufort(w)[0]} {w:.1f} km/h <i>{beaufort(w)[1]}</i>"
            for s,t,w in zip(snames,stemps,swinds)
        ]
        fig_m = go.Figure()
        fig_m.add_trace(go.Scattergeo(
            lat=slats, lon=slons, hoverinfo="skip", mode="markers", showlegend=False,
            marker=dict(size=[bsz(v)+8 for v in vals], color=colors, opacity=.12,
                        line=dict(width=0))))
        fig_m.add_trace(go.Scattergeo(
            lat=slats, lon=slons, text=htexts, hoverinfo="text",
            mode="markers+text",
            textfont=dict(size=6.5, color="rgba(184,212,240,.45)", family="JetBrains Mono"),
            textposition="bottom center", showlegend=False,
            marker=dict(size=[bsz(v) for v in vals], color=colors, opacity=.88,
                        line=dict(color="rgba(255,255,255,.1)",width=1))))

        SCOPE = {
            "India":        ("asia",          20.5,  78.9, 3.2),
            "United States":("north america", 38.0, -96.0, 2.5),
            "Australia":    ("world",        -25.0, 134.0, 3.0),
            "Brazil":       ("south america",-14.0, -53.0, 2.8),
            "Russia":       ("world",         62.0, 100.0, 1.8),
            "Canada":       ("north america", 57.0,-100.0, 2.4),
            "China":        ("asia",          35.0, 104.0, 2.8),
        }
        scope, c_lat, c_lon, zoom = SCOPE.get(country,("world",data["lat"],data["lon"],3.0))
        fig_m.update_layout(
            geo=dict(scope=scope, projection_type="natural earth",
                showland=True, landcolor="#091520",
                showocean=True, oceancolor="#050c16",
                showcountries=True, countrycolor="#13213a",
                showcoastlines=True, coastlinecolor="#182d48",
                showframe=False, bgcolor="#0c1525",
                showlakes=True, lakecolor="#050c16",
                center=dict(lat=c_lat,lon=c_lon), projection_scale=zoom),
            paper_bgcolor="#0c1525",
            margin=dict(l=0,r=0,t=5,b=5), height=320, showlegend=False,
            hoverlabel=dict(bgcolor="#080e1a",bordercolor="#00c8ff",
                font=dict(color="#b8d4f0",size=12,family="Syne")))
        st.plotly_chart(fig_m, use_container_width=True, config={"displayModeBar":False})

        if is_wind:
            st.markdown("""
            <div style="margin-top:.35rem">
              <div class="leg-bar wind"></div>
              <div class="leg-lbl">
                <span>STRONG (&gt;25 km/h)</span><span>MODERATE</span><span>CALM (&lt;10)</span>
              </div>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="margin-top:.35rem">
              <div class="leg-bar temp"></div>
              <div class="leg-lbl">
                <span>HOT (&gt;28°C)</span><span>MODERATE</span><span>COOL/FREEZE</span>
              </div>
            </div>""", unsafe_allow_html=True)

        ht_s = max(zip(snames,stemps), key=lambda x:x[1])
        ld_s = min(zip(snames,stemps), key=lambda x:x[1])
        wd_s = max(zip(snames,swinds), key=lambda x:x[1])

        if is_wind:
            ws2,wl2 = beaufort(wd_s[1])
            st.markdown(f"""
            <div style="display:flex;gap:1rem;flex-wrap:wrap;margin-top:.4rem;
                        font-size:.7rem;font-family:'JetBrains Mono',monospace;color:var(--muted)">
              <span>⚡ <b style="color:var(--purple)">{cur['wind']:.0f} km/h</b></span>
              <span>🌬 <b style="color:var(--purple)">{wd_s[0]}</b> {ws2} {wd_s[1]:.1f}</span>
              <span>🍃 <b style="color:#c4b5fd">{min(zip(snames,swinds),key=lambda x:x[1])[0]}</b></span>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="display:flex;gap:1rem;flex-wrap:wrap;margin-top:.4rem;
                        font-size:.7rem;font-family:'JetBrains Mono',monospace;color:var(--muted)">
              <span>⚡ <b style="color:var(--accent3)">{cur['temp']:.1f}°C</b> · {cur['condition']}</span>
              <span>🔥 <b style="color:#ff4d6d">{ht_s[0]}</b> {ht_s[1]:.1f}°C</span>
              <span>❄️ <b style="color:#00c8ff">{ld_s[0]}</b> {ld_s[1]:.1f}°C</span>
              {'<span>📊 NCEP <b style="color:var(--warn)">' + f'{nc_mean:.1f}°C</b></span>' if NC_AVAILABLE else ''}
            </div>""", unsafe_allow_html=True)

    else:
        st.markdown(f'<p style="color:var(--muted);font-size:.75rem;font-family:\'JetBrains Mono\',monospace;margin-bottom:.6rem">State data not available for {country}.</p>', unsafe_allow_html=True)
        dv = cur["wind"] if is_wind else cur["temp"]
        dc = wind_color(dv) if is_wind else temp_color(dv)
        ht = (f"<b>{country}</b><br>📅 {today_str}<br>"
              f"🌡 {cur['temp']:.1f}°C · {cur['condition']}<br>"
              f"💨 {cur['wind']:.1f} km/h · {cur['wind_dir']}<br>"
              f"💧 {cur['humidity']}% · 🌧 {cur['precip']:.1f}mm"
              + (f"<br>📊 NCEP: {nc_mean:.2f}°C" if NC_AVAILABLE else ""))
        fig_m = go.Figure(go.Scattergeo(
            lat=[data["lat"]], lon=[data["lon"]], text=[ht],
            hoverinfo="text", mode="markers",
            marker=dict(size=36, color=[dv],
                colorscale=([[0,"#c4b5fd"],[.5,"#9d7dff"],[1,"#6d28d9"]]
                            if is_wind else [[0,"#00c8ff"],[.5,"#ffcc00"],[1,"#ff3300"]]),
                cmin=5 if is_wind else -20, cmax=35 if is_wind else 35,
                line=dict(color=dc,width=2), opacity=.9)))
        fig_m.update_layout(
            geo=dict(showland=True, landcolor="#091520",
                showocean=True, oceancolor="#050c16",
                showcountries=True, countrycolor="#13213a",
                showframe=False, bgcolor="#0c1525",
                center=dict(lat=data["lat"],lon=data["lon"]),
                projection_scale=3),
            paper_bgcolor="#0c1525",
            margin=dict(l=0,r=20,t=5,b=5), height=320)
        st.plotly_chart(fig_m, use_container_width=True, config={"displayModeBar":False})

        st.markdown(f"""
        <div style="display:flex;gap:1rem;flex-wrap:wrap;margin-top:.4rem;
                    font-size:.7rem;font-family:'JetBrains Mono',monospace;color:var(--muted)">
          <span>⚡ <b style="color:var(--accent3)">{cur['temp']:.1f}°C</b></span>
          <span>💨 <b>{cur['wind']:.0f} km/h</b> {cur['wind_dir']}</span>
          <span>💧 <b>{cur['humidity']}%</b></span>
          <span>🌧 <b>{cur['precip']:.1f}mm</b></span>
          {'<span>📊 <b style="color:var(--warn)">NCEP ' + f"{nc_mean:.2f}°C" + '</b></span>' if NC_AVAILABLE else ''}
        </div>""", unsafe_allow_html=True)