import streamlit as st
import json
import os
import datetime
import pandas as pd

# =========================================================
# APP CONFIG & PERSISTENCE
# =========================================================
DATA_FILE = "brieftauben_data.json"

st.set_page_config(
    page_title="SG N+P Grotenhoff - Brieftaubenzucht",
    layout="wide",
    page_icon="🕊️"
)

# Custom Styling
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stButton>button { 
        background-color: #1b5e20; 
        color: white; 
        border-radius: 12px; 
        font-weight: bold; 
        font-size: 1.1rem;
        padding: 12px 16px;
        width: 100%; 
        box-shadow: 0 3px 6px rgba(0,0,0,0.15);
    }
    .stButton>button:hover { background-color: #2e7d32; color: white; }
    
    .login-box {
        max-width: 450px;
        margin: 40px auto;
        padding: 30px;
        background-color: #ffffff;
        border-radius: 16px;
        border: 2px solid #1b5e20;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    
    .note-banner {
        background-color: #fff8e1;
        border-left: 8px solid #f57f17;
        padding: 16px;
        border-radius: 10px;
        margin-bottom: 20px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.08);
        color: #212121;
        font-size: 1.15rem;
        line-height: 1.5;
    }
    
    .note-box {
        background-color: #f1f8e9;
        border: 1px solid #c8e6c9;
        border-left: 5px solid #2e7d32;
        padding: 10px 14px;
        border-radius: 8px;
        margin-bottom: 8px;
        color: #111111;
        font-size: 1.05rem;
        font-weight: 500;
    }
    
    .task-done { background-color: #d1e7dd; color: #0f5132; padding: 12px 16px; border-radius: 8px; font-weight: bold; font-size: 1.05rem; margin-bottom: 8px; }
    .task-open { background-color: #fff3cd; color: #664d03; padding: 12px 16px; border-radius: 8px; font-weight: bold; font-size: 1.05rem; margin-bottom: 8px; }
    </style>
""", unsafe_allow_html=True)

# User Passwords
USER_PASSWORDS = {
    "Norbert": "230600",
    "Paul": "210601",
    "H-J": "123456"
}

def get_default_data():
    today_str = datetime.date.today().isoformat()
    return {
        "title": "SG N+P Grotenhoff — Brieftaubenzucht",
        "notice": "Willkommen! Hier können Nachrichten & Hinweise für den Schlag hinterlassen werden.",
        "standard_times": {
            "witwer_futter_am": "07:00",
            "witwer_freiflug_am": "07:30",
            "witwer_futter_pm": "17:00",
            "witwer_freiflug_pm": "17:30"
        },
        "standard_week_plan": {
            "Montag": {"futter": "Reise-Mischung leicht", "wasser": "Frisches Wasser + Elektrolyte", "note": "Körner gewogen"},
            "Dienstag": {"futter": "Aufbau-Mischung", "wasser": "Frisches Wasser + Vitamine", "note": ""},
            "Mittwoch": {"futter": "Aufbau-Mischung + Hanf", "wasser": "Reines Trinkwasser", "note": ""},
            "Donnerstag": {"futter": "Energiemischung", "wasser": "Tränke mit Kräuterextrakt", "note": ""},
            "Freitag": {"futter": "Power-Mix 80%", "wasser": "Reines Trinkwasser", "note": "Einsatztag beachten"},
            "Samstag": {"futter": "Diät-Körner", "wasser": "Traubenzucker + Mineralien", "note": "Flugtag / Rückkehr"},
            "Sonntag": {"futter": "Säuberungs-Mischung", "wasser": "Kräutertee", "note": "Entspannung"}
        },
        "current_week_plan": {},
        "round_pairing_dates": {
            "Reiseschlag_1. Brut": "2026-02-14",
            "Zuchtschlag_1. Brut": "2026-02-14",
            "Reiseschlag_2. Brut": "2026-03-20",
            "Zuchtschlag_2. Brut": "2026-03-20"
        },
        "daily_tasks": {
            today_str: {
                "witwer_futter_am": {"done": False, "time": "", "by": ""},
                "witwer_freiflug_am": {"done": False, "time": "", "by": ""},
                "witwer_futter_pm": {"done": False, "time": "", "by": ""},
                "witwer_freiflug_pm": {"done": False, "time": "", "by": ""},
                "witwer_reinigung": {"done": False, "time": "", "by": ""},
                "witwen_reinigung": {"done": False, "time": "", "by": ""},
                "witwen_futter": {"done": False, "time": "", "by": ""},
                "zucht_futter": {"done": False, "time": "", "by": ""},
                "uebrige_futter": {"done": False, "time": "", "by": ""},
                "zucht_reinigung_woche": {"done": False, "time": "", "by": ""},
                "uebrige_reinigung_woche": {"done": False, "time": "", "by": ""}
            }
        },
        "pigeons": [
            {
                "ring": "01632-22-101", "name": "Der 101er", "year": 2022, "color": "Gehämmert", "group": "Witwer", 
                "father": "01632-18-50", "mother": "01632-19-88",
                "eye": "Glas-Auge", "wing": "Dunkel", "body": "Groß", "feather": "Gut", "back": "Stark",
                "reason_archived": "", "notes": []
            },
            {
                "ring": "01632-21-204", "name": "Blauer Velo", "year": 2021, "color": "Blau", "group": "Zuchtvogel", 
                "father": "01632-16-12", "mother": "01632-17-05",
                "eye": "Farb-Auge", "wing": "Hell", "body": "Kurz", "feather": "Gut", "back": "Stark",
                "reason_archived": "", "notes": []
            },
            {
                "ring": "01632-23-305", "name": "Die 305", "year": 2023, "color": "Gehämmert", "group": "Witwen", 
                "father": "01632-20-01", "mother": "01632-21-90",
                "eye": "Scheck-Auge", "wing": "Dunkel", "body": "Klein", "feather": "Normal", "back": "Stark",
                "reason_archived": "", "notes": []
            },
            {
                "ring": "01632-20-402", "name": "Zucht-Perle", "year": 2020, "color": "Fahl", "group": "Zuchtweibchen", 
                "father": "01632-15-77", "mother": "01632-16-33",
                "eye": "Glas-Auge", "wing": "Hell", "body": "Lang", "feather": "Gut", "back": "Stark",
                "reason_archived": "", "notes": []
            }
        ],
        "pairs": [
            {
                "id": "P1", "schlag": "Reiseschlag", "zuchtrunde": "1. Brut",
                "vogel": "01632-22-101", "weibchen": "01632-23-305",
                "verpaart_am": "2026-02-14", "ei1": "2026-02-22", "ei2": "2026-02-24",
                "schlupf": "2026-03-13", "junge": ["01632-26-501", "01632-26-502"]
            }
        ],
        "archive_weeks": []
    }

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
                defaults = get_default_data()
                for k, v in defaults.items():
                    if k not in d:
                        d[k] = v
                return d
        except Exception:
            return get_default_data()
    return get_default_data()

def save_data(d):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

# =========================================================
# LOGIN SCREEN (FESTES EINLOGGEN)
# =========================================================
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
if "current_user" not in st.session_state:
    st.session_state["current_user"] = ""

if not st.session_state["logged_in"]:
    st.title("🔒 SG N+P Grotenhoff")
    st.subheader("Anmeldung zur Schlagverwaltung")
    
    with st.form("login_form"):
        st.markdown("### Bitte wähle deinen Namen & gib dein Passwort ein:")
        user_choice = st.selectbox("Benutzer auswählen:", ["Norbert", "Paul", "H-J"])
        password_input = st.text_input("Passwort:", type="password")
        submit_login = st.form_submit_button("🔑 Jetzt Einloggen")
        
        if submit_login:
            expected_pw = USER_PASSWORDS.get(user_choice)
            if password_input == expected_pw:
                st.session_state["logged_in"] = True
                st.session_state["current_user"] = user_choice
                st.success(f"Willkommen, {user_choice}! Du wurdest erfolgreich eingeloggt.")
                st.rerun()
            else:
                st.error("❌ Falsches Passwort! Bitte versuche es erneut.")
    st.stop()

# =========================================================
# LOGGED IN APP AREA
# =========================================================
data = load_data()
current_user = st.session_state["current_user"]

# Header with Logout Button
col_h1, col_h2 = st.columns([3, 1])
with col_h1:
    st.title("🕊️ SG N+P Grotenhoff")
    st.caption(f"Eingeloggt als: **{current_user}**")
with col_h2:
    st.write("")
    if st.button("🚪 Abmelden"):
        st.session_state["logged_in"] = False
        st.session_state["current_user"] = ""
        st.rerun()

st.divider()

menu = st.radio(
    "Hauptmenü",
    [
        "📋 Tagesaufgaben",
        "🎯 Anpaarungs-Finder",
        "🕊️ Taubenbestand",
        "🐣 Jungtauben-Liste",
        "🪦 Ehemaliger Bestand",
        "📅 Witwer-Wochenplan",
        "🥚 Paare & Zuchtrunden",
        "📁 Wochen-Archiv",
        "⚙️ Einstellungen"
    ],
    horizontal=True
)

today_str = datetime.date.today().isoformat()
if today_str not in data["daily_tasks"]:
    data["daily_tasks"][today_str] = {
        "witwer_futter_am": {"done": False, "time": "", "by": ""},
        "witwer_freiflug_am": {"done": False, "time": "", "by": ""},
        "witwer_futter_pm": {"done": False, "time": "", "by": ""},
        "witwer_freiflug_pm": {"done": False, "time": "", "by": ""},
        "witwer_reinigung": {"done": False, "time": "", "by": ""},
        "witwen_reinigung": {"done": False, "time": "", "by": ""},
        "witwen_futter": {"done": False, "time": "", "by": ""},
        "zucht_futter": {"done": False, "time": "", "by": ""},
        "uebrige_futter": {"done": False, "time": "", "by": ""},
        "zucht_reinigung_woche": {"done": False, "time": "", "by": ""},
        "uebrige_reinigung_woche": {"done": False, "time": "", "by": ""}
    }
    save_data(data)

# =========================================================
# 1. TAGESAUFGABEN
# =========================================================
if menu == "📋 Tagesaufgaben":
    st.markdown(f"""
    <div class="note-banner">
        📌 <strong>Anweisung / Schlag-Notiz für den Partner:</strong><br>
        <span style="font-size: 1.25rem; font-weight: bold; color: #000000;">"{data.get('notice', 'Keine aktuellen Hinweise')}"</span>
    </div>
    """, unsafe_allow_html=True)
    
    with st.expander("✏️ Notiz / Anweisung für Partner ändern"):
        new_notice = st.text_input("Neue Nachricht hinterlassen:", data.get("notice", ""))
        if st.button("Notiz speichern"):
            data["notice"] = new_notice
            save_data(data)
            st.success("Notiz aktualisiert!")
            st.rerun()

    st.subheader(f"📋 Tagesaufgaben ({datetime.date.today().strftime('%d.%m.%Y')})")

    tasks = data["daily_tasks"][today_str]
    times = data.get("standard_times", {})

    st.markdown("### 🥌 Witwervögel (2x Fütterung + Freiflug)")
    
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.markdown(f"**Morgen-Fütterung** *(Soll: {times.get('witwer_futter_am', '07:00')} Uhr)*")
        item = tasks.get("witwer_futter_am", {"done": False, "time": "", "by": ""})
        if item["done"]:
            st.markdown(f"<div class='task-done'>✅ Erledigt um {item['time']} (von {item['by']})</div>", unsafe_allow_html=True)
            if st.button("Rückgängig", key="undo_wfam"): item["done"] = False; save_data(data); st.rerun()
        else:
            if st.button("✅ JETZT abhaken (Morgen-Fütterung)", key="do_wfam"):
                item["done"] = True; item["time"] = datetime.datetime.now().strftime("%H:%M"); item["by"] = current_user
                tasks["witwer_futter_am"] = item; save_data(data); st.rerun()

        st.markdown(f"**Morgen-Freiflug** *(Soll: {times.get('witwer_freiflug_am', '07:30')} Uhr)*")
        item = tasks.get("witwer_freiflug_am", {"done": False, "time": "", "by": ""})
        if item["done"]:
            st.markdown(f"<div class='task-done'>✅ Erledigt um {item['time']} (von {item['by']})</div>", unsafe_allow_html=True)
            if st.button("Rückgängig", key="undo_wfram"): item["done"] = False; save_data(data); st.rerun()
        else:
            if st.button("✅ JETZT abhaken (Morgen-Freiflug)", key="do_wfram"):
                item["done"] = True; item["time"] = datetime.datetime.now().strftime("%H:%M"); item["by"] = current_user
                tasks["witwer_freiflug_am"] = item; save_data(data); st.rerun()

    with col_t2:
        st.markdown(f"**Abend-Fütterung** *(Soll: {times.get('witwer_futter_pm', '17:00')} Uhr)*")
        item = tasks.get("witwer_futter_pm", {"done": False, "time": "", "by": ""})
        if item["done"]:
            st.markdown(f"<div class='task-done'>✅ Erledigt um {item['time']} (von {item['by']})</div>", unsafe_allow_html=True)
            if st.button("Rückgängig", key="undo_wfpm"): item["done"] = False; save_data(data); st.rerun()
        else:
            if st.button("✅ JETZT abhaken (Abend-Fütterung)", key="do_wfpm"):
                item["done"] = True; item["time"] = datetime.datetime.now().strftime("%H:%M"); item["by"] = current_user
                tasks["witwer_futter_pm"] = item; save_data(data); st.rerun()

        st.markdown(f"**Abend-Freiflug** *(Soll: {times.get('witwer_freiflug_pm', '17:30')} Uhr)*")
        item = tasks.get("witwer_freiflug_pm", {"done": False, "time": "", "by": ""})
        if item["done"]:
            st.markdown(f"<div class='task-done'>✅ Erledigt um {item['time']} (von {item['by']})</div>", unsafe_allow_html=True)
            if st.button("Rückgängig", key="undo_wfrpm"): item["done"] = False; save_data(data); st.rerun()
        else:
            if st.button("✅ JETZT abhaken (Abend-Freiflug)", key="do_wfrpm"):
                item["done"] = True; item["time"] = datetime.datetime.now().strftime("%H:%M"); item["by"] = current_user
                tasks["witwer_freiflug_pm"] = item; save_data(data); st.rerun()

    st.divider()
    st.markdown("### 🌾 Fütterung / Versorgung der übrigen Tauben")
    col_f1, col_f2, col_f3 = st.columns(3)
    
    with col_f1:
        st.markdown("**Fütterung: Witwen**")
        item = tasks.get("witwen_futter", {"done": False, "time": "", "by": ""})
        if item["done"]:
            st.markdown(f"<div class='task-done'>✅ Versorgt um {item['time']} ({item['by']})</div>", unsafe_allow_html=True)
            if st.button("Rückgängig", key="undo_wwfut"): item["done"] = False; save_data(data); st.rerun()
        else:
            if st.button("✅ Witwen gefüttert", key="do_wwfut"):
                item["done"] = True; item["time"] = datetime.datetime.now().strftime("%H:%M"); item["by"] = current_user
                tasks["witwen_futter"] = item; save_data(data); st.rerun()

    with col_f2:
        st.markdown("**Fütterung: Zuchtschlag**")
        item = tasks.get("zucht_futter", {"done": False, "time": "", "by": ""})
        if item["done"]:
            st.markdown(f"<div class='task-done'>✅ Versorgt um {item['time']} ({item['by']})</div>", unsafe_allow_html=True)
            if st.button("Rückgängig", key="undo_zfut"): item["done"] = False; save_data(data); st.rerun()
        else:
            if st.button("✅ Zuchtschlag gefüttert", key="do_zfut"):
                item["done"] = True; item["time"] = datetime.datetime.now().strftime("%H:%M"); item["by"] = current_user
                tasks["zucht_futter"] = item; save_data(data); st.rerun()

    with col_f3:
        st.markdown("**Fütterung: Jungtauben / Übrige**")
        item = tasks.get("uebrige_futter", {"done": False, "time": "", "by": ""})
        if item["done"]:
            st.markdown(f"<div class='task-done'>✅ Versorgt um {item['time']} ({item['by']})</div>", unsafe_allow_html=True)
            if st.button("Rückgängig", key="undo_ufut"): item["done"] = False; save_data(data); st.rerun()
        else:
            if st.button("✅ Übrige / Junge gefüttert", key="do_ufut"):
                item["done"] = True; item["time"] = datetime.datetime.now().strftime("%H:%M"); item["by"] = current_user
                tasks["uebrige_futter"] = item; save_data(data); st.rerun()

    st.divider()
    st.markdown("### 🧹 Schlagreinigung (Täglich & Wöchentlich)")
    col_c1, col_c2 = st.columns(2)
    
    with col_c1:
        st.markdown("**Tägliche Reinigung: Witwerschlag**")
        item = tasks.get("witwer_reinigung", {"done": False, "time": "", "by": ""})
        if item["done"]:
            st.markdown(f"<div class='task-done'>✅ Gereinigt um {item['time']} ({item['by']})</div>", unsafe_allow_html=True)
            if st.button("Rückgängig", key="undo_wrein"): item["done"] = False; save_data(data); st.rerun()
        else:
            if st.button("✅ Witwer-Reinigung abhaken", key="do_wrein"):
                item["done"] = True; item["time"] = datetime.datetime.now().strftime("%H:%M"); item["by"] = current_user
                tasks["witwer_reinigung"] = item; save_data(data); st.rerun()

        st.markdown("**Tägliche Reinigung: Witwenschlag**")
        item = tasks.get("witwen_reinigung", {"done": False, "time": "", "by": ""})
        if item["done"]:
            st.markdown(f"<div class='task-done'>✅ Gereinigt um {item['time']} ({item['by']})</div>", unsafe_allow_html=True)
            if st.button("Rückgängig", key="undo_wwrein"): item["done"] = False; save_data(data); st.rerun()
        else:
            if st.button("✅ Witwen-Reinigung abhaken", key="do_wwrein"):
                item["done"] = True; item["time"] = datetime.datetime.now().strftime("%H:%M"); item["by"] = current_user
                tasks["witwen_reinigung"] = item; save_data(data); st.rerun()

    with col_c2:
        st.markdown("**Wöchentliche Reinigung: Zuchtschlag**")
        item = tasks.get("zucht_reinigung_woche", {"done": False, "time": "", "by": ""})
        if item["done"]:
            st.markdown(f"<div class='task-done'>✅ Zuchtschlag diese Woche gereinigt am {item['time']} ({item['by']})</div>", unsafe_allow_html=True)
            if st.button("Rückgängig", key="undo_zrein"): item["done"] = False; save_data(data); st.rerun()
        else:
            if st.button("✅ Zuchtschlag-Reinigung (Woche) abhaken", key="do_zrein"):
                item["done"] = True; item["time"] = datetime.datetime.now().strftime("%d.%m. %H:%M"); item["by"] = current_user
                tasks["zucht_reinigung_woche"] = item; save_data(data); st.rerun()

        st.markdown("**Wöchentliche Reinigung: Übrige Schläge / Jungtauben**")
        item = tasks.get("uebrige_reinigung_woche", {"done": False, "time": "", "by": ""})
        if item["done"]:
            st.markdown(f"<div class='task-done'>✅ Übrige Schläge gereinigt am {item['time']} ({item['by']})</div>", unsafe_allow_html=True)
            if st.button("Rückgängig", key="undo_urein"): item["done"] = False; save_data(data); st.rerun()
        else:
            if st.button("✅ Übrige Schläge-Reinigung (Woche) abhaken", key="do_urein"):
                item["done"] = True; item["time"] = datetime.datetime.now().strftime("%d.%m. %H:%M"); item["by"] = current_user
                tasks["uebrige_reinigung_woche"] = item; save_data(data); st.rerun()

# =========================================================
# 2. ANPAARUNGS-FINDER
# =========================================================
elif menu == "🎯 Anpaarungs-Finder":
    st.subheader("🎯 Anpaarungs-Finder")
    st.markdown("Filtere euren Bestand nach körperlichen Merkmalen, um den perfekten Zuchtpartner zu finden.")

    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        f_sex = st.selectbox("1. Geschlecht suchen:", ["Alle", "♂️ Vögel (Witwer & Zucht)", "♀️ Weibchen (Witwen & Zucht)"])
        f_eye = st.selectbox("Augenfarbe:", ["Alle", "Farb-Auge", "Glas-Auge", "Scheck-Auge"])
    with col_f2:
        f_wing = st.selectbox("Unterm Flügel:", ["Alle", "Hell", "Dunkel"])
        f_body = st.selectbox("Körperbau:", ["Alle", "Groß", "Klein", "Lang", "Kurz"])
    with col_f3:
        f_feather = st.selectbox("Gefieder:", ["Alle", "Gut", "Normal", "Schlecht"])
        f_back = st.selectbox("Rücken:", ["Alle", "Stark", "Schwach"])

    results = []
    for p in data["pigeons"]:
        if p["group"] == "Ehemaliger Bestand": continue
        if f_sex == "♂️ Vögel (Witwer & Zucht)" and p["group"] not in ["Witwer", "Zuchtvogel"]: continue
        if f_sex == "♀️ Weibchen (Witwen & Zucht)" and p["group"] not in ["Witwen", "Zuchtweibchen"]: continue
        if f_eye != "Alle" and p.get("eye") != f_eye: continue
        if f_wing != "Alle" and p.get("wing") != f_wing: continue
        if f_body != "Alle" and p.get("body") != f_body: continue
        if f_feather != "Alle" and p.get("feather") != f_feather: continue
        if f_back != "Alle" and p.get("back") != f_back: continue
        results.append(p)

    st.success(f"🎯 **{len(results)} passende Taube(n)** gefunden:")
    for r in results:
        st.markdown(f"• 🕊️ **{r['ring']}** ({r['name']}) — *{r['group']}* | Auge: **{r.get('eye','-')}** | Flügel: **{r.get('wing','-')}** | Körper: **{r.get('body','-')}** | Gefieder: **{r.get('feather','-')}** | Rücken: **{r.get('back','-')}**")

# =========================================================
# 3. TAUBENBESTAND (INKLUSIVE EDITIEREN & LÖSCHEN)
# =========================================================
elif menu == "🕊️ Taubenbestand":
    st.subheader("🕊️ Aktiver Taubenbestand")
    search_q = st.text_input("🔍 Taube nach Ringnummer oder Name suchen:", "").strip().lower()
    
    group_tabs = st.tabs(["♂️ Witwer", "♀️ Witwen", "♂️ Zuchtvögel", "♀️ Zuchtweibchen"])
    groups = ["Witwer", "Witwen", "Zuchtvogel", "Zuchtweibchen", "Ehemaliger Bestand"]
    
    for g_idx, g_name in enumerate(["Witwer", "Witwen", "Zuchtvogel", "Zuchtweibchen"]):
        with group_tabs[g_idx]:
            filtered = [p for p in data["pigeons"] if p["group"] == g_name and (search_q in p["ring"].lower() or search_q in p["name"].lower())]
            for p in filtered:
                with st.expander(f"🕊️ **{p['ring']}** — {p['name']} ({p['color']}, Jg. {p['year']})"):
                    col_det1, col_det2 = st.columns(2)
                    with col_det1:
                        st.markdown(f"**Ring:** {p['ring']} | **Name:** {p['name']}")
                        st.markdown(f"**Auge:** {p.get('eye','-')} | **Flügel:** {p.get('wing','-')}")
                        st.markdown(f"**Körper:** {p.get('body','-')} | **Gefieder:** {p.get('feather','-')} | **Rücken:** {p.get('back','-')}")
                        st.markdown(f"**Vater:** {p.get('father','-')} | **Mutter:** {p.get('mother','-')}")
                    with col_det2:
                        st.markdown("**Gruppe / Status wechseln:**")
                        new_grp = st.selectbox("Verschieben nach:", groups, index=groups.index(p["group"]), key=f"grp_sel_{p['ring']}")
                        if new_grp != p["group"]:
                            p["group"] = new_grp
                            if new_grp == "Ehemaliger Bestand": p["reason_archived"] = "In ehemaligen Bestand verschoben"
                            save_data(data); st.success(f"Verschoben zu {new_grp}!"); st.rerun()

                    # FORMULAR: Taube bearbeiten
                    with st.expander(f"✏️ **Taube {p['ring']} bearbeiten / Stammdaten ändern**"):
                        with st.form(key=f"edit_pigeon_{p['ring']}"):
                            col_e1, col_e2, col_e3 = st.columns(3)
                            with col_e1:
                                edit_ring = st.text_input("Ringnummer:", p["ring"])
                                edit_name = st.text_input("Name:", p["name"])
                                edit_year = st.number_input("Jahrgang:", 2010, 2030, int(p.get("year", 2024)))
                                edit_color = st.text_input("Farbe:", p.get("color", "Blau"))
                            with col_e2:
                                edit_eye = st.selectbox("Augenfarbe:", ["Farb-Auge", "Glas-Auge", "Scheck-Auge"], index=["Farb-Auge", "Glas-Auge", "Scheck-Auge"].index(p.get("eye", "Farb-Auge")) if p.get("eye") in ["Farb-Auge", "Glas-Auge", "Scheck-Auge"] else 0)
                                edit_wing = st.selectbox("Unterm Flügel:", ["Hell", "Dunkel"], index=0 if p.get("wing")=="Hell" else 1)
                                edit_father = st.text_input("Ringnummer Vater:", p.get("father", ""))
                            with col_e3:
                                edit_body = st.selectbox("Körperbau:", ["Groß", "Klein", "Lang", "Kurz"], index=["Groß", "Klein", "Lang", "Kurz"].index(p.get("body", "Groß")) if p.get("body") in ["Groß", "Klein", "Lang", "Kurz"] else 0)
                                edit_feather = st.selectbox("Gefieder:", ["Gut", "Normal", "Schlecht"], index=["Gut", "Normal", "Schlecht"].index(p.get("feather", "Gut")) if p.get("feather") in ["Gut", "Normal", "Schlecht"] else 0)
                                edit_back = st.selectbox("Rücken:", ["Stark", "Schwach"], index=0 if p.get("back")=="Stark" else 1)
                                edit_mother = st.text_input("Ringnummer Mutter:", p.get("mother", ""))

                            if st.form_submit_button("💾 Änderungen an dieser Taube speichern"):
                                p["ring"] = edit_ring
                                p["name"] = edit_name
                                p["year"] = int(edit_year)
                                p["color"] = edit_color
                                p["eye"] = edit_eye
                                p["wing"] = edit_wing
                                p["body"] = edit_body
                                p["feather"] = edit_feather
                                p["back"] = edit_back
                                p["father"] = edit_father
                                p["mother"] = edit_mother
                                save_data(data)
                                st.success("Stammdaten der Taube erfolgreich aktualisiert!")
                                st.rerun()

                    # REITER: Taube ersatzlos löschen
                    with st.expander(f"⚠️ **Taube {p['ring']} ersatzlos löschen**"):
                        st.warning(f"Achtung: Dies löscht die Taube {p['ring']} vollständig aus der Datenbank.")
                        confirm_del = st.checkbox(f"Ja, Taube {p['ring']} wirklich endgültig löschen", key=f"chk_del_{p['ring']}")
                        if st.button("🗑️ Taube JETZT ersatzlos löschen", key=f"btn_del_{p['ring']}"):
                            if confirm_del:
                                data["pigeons"].remove(p)
                                save_data(data)
                                st.success(f"Taube {p['ring']} wurde vollständig gelöscht.")
                                st.rerun()
                            else:
                                st.error("Bitte bestätige zuerst das Häkchen zum Löschen.")

                    st.divider()
                    st.markdown("#### 📝 Form- & Beobachtungsnotizen")
                    for n in p.get("notes", []):
                        st.markdown(f"""
                        <div class="note-box">
                            📌 <strong>{n['date']}</strong> (von {n['by']}):<br>
                            <span style="font-size: 1.1rem; color: #000000; font-weight: bold;">{n['text']}</span>
                        </div>
                        """, unsafe_allow_html=True)
                        
                    new_n = st.text_input("Neue Notiz / Formbeobachtung eintragen:", key=f"nin_{p['ring']}")
                    if st.button("Notiz speichern", key=f"nbtn_{p['ring']}"):
                        if new_n:
                            if "notes" not in p: p["notes"] = []
                            p["notes"].append({"date": datetime.datetime.now().strftime("%d.%m.%Y %H:%M"), "by": current_user, "text": new_n})
                            save_data(data); st.rerun()

    st.divider()
    st.markdown("### ➕ Neue Taube anlegen")
    with st.form("add_pigeon_full"):
        c1, c2, c3 = st.columns(3)
        with c1:
            r_in = st.text_input("Ringnummer (z. B. 01632-24-500):")
            n_in = st.text_input("Name:")
            y_in = st.number_input("Jahrgang:", 2015, 2030, 2024)
            col_in = st.text_input("Farbe:", "Blau")
        with c2:
            g_in = st.selectbox("Gruppe:", ["Witwer", "Witwen", "Zuchtvogel", "Zuchtweibchen"])
            eye_in = st.selectbox("Augenfarbe:", ["Farb-Auge", "Glas-Auge", "Scheck-Auge"])
            wing_in = st.selectbox("Unterm Flügel:", ["Hell", "Dunkel"])
        with c3:
            body_in = st.selectbox("Körperbau:", ["Groß", "Klein", "Lang", "Kurz"])
            feather_in = st.selectbox("Gefieder:", ["Gut", "Normal", "Schlecht"])
            back_in = st.selectbox("Rücken:", ["Stark", "Schwach"])
            
        if st.form_submit_button("Taube anlegen"):
            if r_in:
                data["pigeons"].append({
                    "ring": r_in, "name": n_in, "year": int(y_in), "color": col_in,
                    "group": g_in, "eye": eye_in, "wing": wing_in, "body": body_in,
                    "feather": feather_in, "back": back_in, "father": "", "mother": "",
                    "reason_archived": "", "notes": []
                })
                save_data(data); st.success(f"Taube {r_in} angelegt!"); st.rerun()

# =========================================================
# 4. JUNGTAUBEN-LISTE & CSV-EXPORT
# =========================================================
elif menu == "🐣 Jungtauben-Liste":
    st.subheader("🐣 Jungtauben-Liste & Nachzucht-Übersicht")
    st.caption("Übersicht aller geschlüpften Jungtauben mit Vater- & Mutter-Zuordnung.")

    jungtauben_list = []
    for pair in data["pairs"]:
        for j_ring in pair.get("junge", []):
            if j_ring:
                jungtauben_list.append({
                    "Jungtaube (Ring)": j_ring,
                    "Vater (♂️)": pair.get("vogel", "-"),
                    "Mutter (♀️)": pair.get("weibchen", "-"),
                    "Schlag": pair.get("schlag", "-"),
                    "Zuchtrunde": pair.get("zuchtrunde", "-"),
                    "Schlupfdatum": pair.get("schlupf", "-")
                })

    if not jungtauben_list:
        st.info("Noch keine Jungtauben eingetragen. Gehe zum Reiter 'Paare & Zuchtrunden', um Junge einzutragen.")
    else:
        df_jung = pd.DataFrame(jungtauben_list)
        df_jung = df_jung.sort_values(by="Jungtaube (Ring)")
        
        st.markdown(f"#### Gesamtzahl Nachzucht: **{len(df_jung)} Jungtauben**")
        st.dataframe(df_jung, use_container_width=True, hide_index=True)
        
        csv_data_jung = df_jung.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button(
            label="📥 Jungtaubenliste als Excel / CSV herunterladen",
            data=csv_data_jung,
            file_name=f"Jungtaubenliste_SG_Grotenhoff_{datetime.date.today().strftime('%Y_%m_%d')}.csv",
            mime="text/csv"
        )

# =========================================================
# 5. EHEMALIGER BESTAND
# =========================================================
elif menu == "🪦 Ehemaliger Bestand":
    st.subheader("🪦 Ehemaliger Bestand (Abgang / Tot / Verkauft)")

    arch_pigeons = [p for p in data["pigeons"] if p.get("group") == "Ehemaliger Bestand"]
    if not arch_pigeons:
        st.write("Aktuell befinden sich keine Tauben im ehemaligen Bestand.")
    else:
        for p in arch_pigeons:
            with st.expander(f"🪦 **{p['ring']}** — {p['name']} ({p['color']}, Jg. {p['year']})"):
                col_re1, col_re2 = st.columns(2)
                with col_re1:
                    reason_in = st.text_input("Abgangsgrund eintragen:", p.get("reason_archived", ""), key=f"reas_{p['ring']}")
                    if st.button("Grund speichern", key=f"btn_reas_{p['ring']}"):
                        p["reason_archived"] = reason_in; save_data(data); st.success("Gespeichert!"); st.rerun()
                with col_re2:
                    if st.button("🔄 Wieder aktivieren", key=f"react_{p['ring']}"):
                        p["group"] = "Zuchtvogel" if "vogel" in p['name'].lower() else "Witwer"
                        p["reason_archived"] = ""; save_data(data); st.success("Aktiviert!"); st.rerun()

                st.divider()
                st.warning("Taube komplett aus der Datenbank löschen:")
                chk_arch_del = st.checkbox(f"Endgültig löschen ({p['ring']})", key=f"chk_arch_del_{p['ring']}")
                if st.button(f"🗑️ Taube {p['ring']} ersatzlos löschen", key=f"btn_arch_del_{p['ring']}"):
                    if chk_arch_del:
                        data["pigeons"].remove(p)
                        save_data(data)
                        st.success(f"Taube {p['ring']} wurde gelöscht.")
                        st.rerun()
                    else:
                        st.error("Bitte bestätige zuerst das Häkchen.")

# =========================================================
# 6. WITWER-WOCHENPLAN
# =========================================================
elif menu == "📅 Witwer-Wochenplan":
    st.subheader("📅 Witwer-Wochenplan")
    plan = data.get("current_week_plan", {})
    if not plan:
        plan = data.get("standard_week_plan", {})
        data["current_week_plan"] = plan; save_data(data)

    col_p1, col_p2 = st.columns(2)
    with col_p1:
        if st.button("📋 Standardwoche-Vorlage laden"):
            data["current_week_plan"] = json.loads(json.dumps(data["standard_week_plan"]))
            save_data(data); st.success("Standardwoche geladen!"); st.rerun()
    with col_p2:
        if st.button("💾 Als neue Standardwoche speichern"):
            data["standard_week_plan"] = json.loads(json.dumps(data["current_week_plan"]))
            save_data(data); st.success("Standardwoche aktualisiert!")

    st.divider()
    days = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
    changed = False

    for day in days:
        if day not in plan: plan[day] = {"futter": "", "wasser": "", "note": ""}
        with st.expander(f"📌 **{day}**", expanded=(day == datetime.date.today().strftime("%A"))):
            f_val = st.text_input(f"Futter + Zusätze ({day}):", plan[day]["futter"], key=f"f_{day}")
            w_val = st.text_input(f"Wasser + Zusätze ({day}):", plan[day]["wasser"], key=f"w_{day}")
            n_val = st.text_input(f"Bemerkungen ({day}):", plan[day]["note"], key=f"n_{day}")
            if f_val != plan[day]["futter"] or w_val != plan[day]["wasser"] or n_val != plan[day]["note"]:
                plan[day]["futter"], plan[day]["wasser"], plan[day]["note"] = f_val, w_val, n_val
                changed = True

    if changed: data["current_week_plan"] = plan; save_data(data)

# =========================================================
# 7. PAARE, ZUCHTRUNDEN, RUNDEN-VERPAARUNGSDATUM, EXPORT & PAARE ZURÜCKSETZEN
# =========================================================
elif menu == "🥚 Paare & Zuchtrunden":
    st.subheader("🥚 Paare, Zuchtrunden & Brutdaten")
    
    col_s1, col_s2 = st.columns(2)
    with col_s1: schlag_sel = st.selectbox("1. Schlag wählen:", ["Reiseschlag", "Zuchtschlag"])
    with col_s2: zucht_sel = st.selectbox("2. Zuchtrunde wählen:", ["1. Brut", "2. Brut", "3. Brut", "Sommerzucht"])

    round_key = f"{schlag_sel}_{zucht_sel}"
    r_dates = data.get("round_pairing_dates", {})
    current_round_date = r_dates.get(round_key, datetime.date.today().isoformat())

    st.markdown(f"### 🗓️ Anpaarungsdatum für **{schlag_sel}** — **{zucht_sel}**")
    
    col_rd1, col_rd2 = st.columns([2, 1])
    with col_rd1:
        try:
            val_d = datetime.date.fromisoformat(current_round_date)
        except Exception:
            val_d = datetime.date.today()
        new_round_date = st.date_input("Festes Verpaarungsdatum für diese Zuchtrunde:", value=val_d)
    with col_rd2:
        if st.button("💾 Anpaarungsdatum für diese Runde speichern"):
            r_dates[round_key] = new_round_date.isoformat()
            data["round_pairing_dates"] = r_dates
            for p in data["pairs"]:
                if p.get("schlag") == schlag_sel and p.get("zuchtrunde") == zucht_sel:
                    p["verpaart_am"] = new_round_date.isoformat()
            save_data(data)
            st.success(f"Anpaarungsdatum für {schlag_sel} ({zucht_sel}) auf {new_round_date.strftime('%d.%m.%Y')} festgelegt!")
            st.rerun()

    st.divider()
    st.markdown(f"### Paare im **{schlag_sel}** — **{zucht_sel}**")

    matching_pairs = [p for p in data["pairs"] if p.get("schlag") == schlag_sel and p.get("zuchtrunde") == zucht_sel]
    
    if not matching_pairs:
        st.info("Noch keine Paare für diese Zuchtrunde eingetragen.")

    for pair in matching_pairs:
        with st.expander(f"🕊️ Paar {pair['id']}: ♂️ {pair['vogel']}  x  ♀️ {pair['weibchen']}"):
            st.markdown(f"**Verpaart am:** {pair.get('verpaart_am', '-')}")
            st.markdown(f"**1. Ei:** {pair.get('ei1', '-')} | **2. Ei:** {pair.get('ei2', '-')} | **Schlupf:** {pair.get('schlupf', '-')}")
            st.markdown(f"**Geschlüpfte Junge:** {', '.join(pair.get('junge', []))}")
            st.divider()
            st.caption("Brutdaten eintragen/bearbeiten:")
            p_vdate = st.text_input(f"Verpaarungsdatum ({pair['id']}):", pair.get("verpaart_am", ""), key=f"vdate_{pair['id']}")
            e1 = st.text_input(f"1. Ei ({pair['id']}):", pair.get("ei1", ""), key=f"e1_{pair['id']}")
            e2 = st.text_input(f"2. Ei ({pair['id']}):", pair.get("ei2", ""), key=f"e2_{pair['id']}")
            sch = st.text_input(f"Schlupfdatum ({pair['id']}):", pair.get("schlupf", ""), key=f"sch_{pair['id']}")
            junge_str = st.text_input(f"Junge Ringnummern (kommagetrennt) ({pair['id']}):", ", ".join(pair.get("junge", [])), key=f"j_{pair['id']}")
            if st.button("Brutdaten speichern", key=f"btn_p_sav_{pair['id']}"):
                pair["verpaart_am"] = p_vdate
                pair["ei1"], pair["ei2"], pair["schlupf"] = e1, e2, sch
                pair["junge"] = [x.strip() for x in junge_str.split(",") if x.strip()]
                save_data(data); st.success("Brutdaten aktualisiert!"); st.rerun()

    # PAARE ZURÜCKSETZEN & LÖSCHEN
    st.divider()
    with st.expander("🔄 **Paare zurücksetzen / löschen**"):
        st.warning("Hier kannst du Paare entweder nur für die aktuell gewählte Runde oder für die gesamte App zurücksetzen.")
        
        col_res1, col_res2 = st.columns(2)
        with col_res1:
            st.markdown(f"**1. Nur Paare dieser Zuchtrunde ({schlag_sel} — {zucht_sel}) zurücksetzen:**")
            chk_res_round = st.checkbox(f"Ja, alle Paare für {schlag_sel} ({zucht_sel}) löschen", key="chk_res_round")
            if st.button("🗑️ Paare dieser Runde löschen", key="btn_res_round"):
                if chk_res_round:
                    data["pairs"] = [p for p in data["pairs"] if not (p.get("schlag") == schlag_sel and p.get("zuchtrunde") == zucht_sel)]
                    save_data(data)
                    st.success(f"Alle Paare für {schlag_sel} ({zucht_sel}) wurden gelöscht.")
                    st.rerun()
                else:
                    st.error("Bitte bestätige zuerst das Häkchen.")

        with col_res2:
            st.markdown("**2. ALLE Paare aller Schläge & Zuchtrunden komplett zurücksetzen:**")
            chk_res_all = st.checkbox("Ja, WIRKLICH ALLE ZUCHTPAARE DER GESAMTEN APP LÖSCHEN", key="chk_res_all")
            if st.button("🚨 ALLE Paare der gesamten App löschen", key="btn_res_all"):
                if chk_res_all:
                    data["pairs"] = []
                    save_data(data)
                    st.success("Alle Paare wurden vollständig zurückgesetzt.")
                    st.rerun()
                else:
                    st.error("Bitte bestätige zuerst das Häkchen.")

    st.divider()
    st.markdown("### 📥 Paare-Liste exportieren")
    
    pairs_export_list = []
    for p in data["pairs"]:
        pairs_export_list.append({
            "Paar ID": p.get("id", ""),
            "Schlag": p.get("schlag", ""),
            "Zuchtrunde": p.get("zuchtrunde", ""),
            "Vogel (♂️)": p.get("vogel", ""),
            "Weibchen (♀️)": p.get("weibchen", ""),
            "Verpaart am": p.get("verpaart_am", ""),
            "1. Ei": p.get("ei1", ""),
            "2. Ei": p.get("ei2", ""),
            "Schlupfdatum": p.get("schlupf", ""),
            "Junge": ", ".join(p.get("junge", []))
        })
    
    if pairs_export_list:
        df_pairs = pd.DataFrame(pairs_export_list)
        st.dataframe(df_pairs, use_container_width=True, hide_index=True)
        
        csv_pairs = df_pairs.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button(
            label="📥 Alle Zuchtpaare & Brutdaten als Excel / CSV herunterladen",
            data=csv_pairs,
            file_name=f"Paare_und_Zuchtrunden_SG_Grotenhoff_{datetime.date.today().strftime('%Y_%m_%d')}.csv",
            mime="text/csv"
        )

    st.divider()
    st.markdown("### ➕ Neues Paar anlegen")
    v_list = [p["ring"] for p in data["pigeons"] if "vogel" in p["group"].lower() or "witwer" in p["group"].lower()]
    w_list = [p["ring"] for p in data["pigeons"] if "weibchen" in p["group"].lower() or "witwe" in p["group"].lower()]
    
    with st.form("new_pair_form"):
        v_sel = st.selectbox("♂️ Vogel auswählen:", v_list if v_list else ["-"])
        w_sel = st.selectbox("♀️ Weibchen auswählen:", w_list if w_list else ["-"])
        try:
            val_pd = datetime.date.fromisoformat(current_round_date)
        except Exception:
            val_pd = datetime.date.today()
        p_date = st.date_input("Verpaarungsdatum:", val_pd)
        if st.form_submit_button("Paar speichern"):
            data["pairs"].append({
                "id": f"P{len(data['pairs'])+1}", "schlag": schlag_sel, "zuchtrunde": zucht_sel,
                "vogel": v_sel, "weibchen": w_sel, "verpaart_am": p_date.isoformat(),
                "ei1": "", "ei2": "", "schlupf": "", "junge": []
            })
            save_data(data); st.success("Neues Paar gespeichert!"); st.rerun()

# =========================================================
# 8. WOCHEN-ARCHIV
# =========================================================
elif menu == "📁 Wochen-Archiv":
    st.subheader("📁 Wochen-Archiv")
    if st.button("📥 Aktuelle Woche abschließen & archivieren"):
        archive_item = {
            "kw": f"KW {datetime.date.today().isocalendar()[1]} ({datetime.date.today().strftime('%Y')})",
            "date_closed": datetime.datetime.now().strftime("%d.%m.%Y %H:%M"),
            "closed_by": current_user,
            "week_plan": json.loads(json.dumps(data.get("current_week_plan", {}))),
            "comments": []
        }
        data["archive_weeks"].append(archive_item); save_data(data); st.success("Archiviert!"); st.rerun()

    for idx, arch in enumerate(reversed(data["archive_weeks"])):
        with st.expander(f"📦 Archiv: **{arch['kw']}** (von {arch['closed_by']})"):
            for c in arch.get("comments", []):
                st.markdown(f"""
                <div class="note-box">
                    ✍️ <strong>{c['date']}</strong> ({c['by']}):<br>
                    <span style="font-size: 1.1rem; color: #000000; font-weight: bold;">{c['text']}</span>
                </div>
                """, unsafe_allow_html=True)
            c_in = st.text_input("Kommentar hinzufügen:", key=f"arch_in_{idx}")
            if st.button("Kommentar speichern", key=f"arch_btn_{idx}"):
                if c_in:
                    if "comments" not in arch: arch["comments"] = []
                    arch["comments"].append({"date": datetime.datetime.now().strftime("%d.%m.%Y %H:%M"), "by": current_user, "text": c_in})
                    save_data(data); st.rerun()

# =========================================================
# 9. EINSTELLUNGEN
# =========================================================
elif menu == "⚙️ Einstellungen":
    st.subheader("⚙️ Einstellungen & Standardzeiten")
    times = data.get("standard_times", {})
    col_st1, col_st2 = st.columns(2)
    with col_st1:
        t_fam = st.text_input("Standard Morgen-Fütterung:", times.get("witwer_futter_am", "07:00"))
        t_fram = st.text_input("Standard Morgen-Freiflug:", times.get("witwer_freiflug_am", "07:30"))
    with col_st2:
        t_fpm = st.text_input("Standard Abend-Fütterung:", times.get("witwer_futter_pm", "17:00"))
        t_frpm = st.text_input("Standard Abend-Freiflug:", times.get("witwer_freiflug_pm", "17:30"))
        
    if st.button("💾 Standardzeiten speichern"):
        data["standard_times"] = {"witwer_futter_am": t_fam, "witwer_freiflug_am": t_fram, "witwer_futter_pm": t_fpm, "witwer_freiflug_pm": t_frpm}
        save_data(data); st.success("Gespeichert!")
