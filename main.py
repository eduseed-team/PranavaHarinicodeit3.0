import streamlit as st
import calendar
from datetime import date, timedelta
from astral import moon
import math

# --- Configuration ---
st.set_page_config(
    page_title="Lunar Calendar",
    page_icon="🌕",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Dynamic Night Sky Background ---
def add_night_sky_background():
    """
    Adds a dynamic, animated starry night sky background and styles the app for a dark theme.
    """
    st.markdown(
        """
        <style>
        /* Base app styling */
        .stApp {
            background-color: #000000;
            background-image:
                radial-gradient(white, rgba(255,255,255,.2) 2px, transparent 40px),
                radial-gradient(white, rgba(255,255,255,.15) 1px, transparent 30px),
                radial-gradient(white, rgba(255,255,255,.1) 2px, transparent 40px),
                radial-gradient(rgba(255,255,255,.4), rgba(255,255,255,.1) 2px, transparent 30px);
            background-size: 550px 550px, 350px 350px, 250px 250px, 150px 150px;
            background-position: 0 0, 40px 60px, 130px 270px, 70px 100px;
            animation: fallings-stars 20s linear infinite;
            color: #FFFFFF;
        }

        @keyframes fallings-stars {
            from {background-position: 0 0, 40px 60px, 130px 270px, 70px 100px;}
            to {background-position: 0 550px, 40px 410px, 130px 520px, 70px 250px;}
        }

        /* Text and Headers */
        h1, h2, h3, .stMarkdown {
            color: #FFFFFF !important;
        }
        
        /* Sidebar styling */
        [data-testid="stSidebar"] {
            background-color: rgba(10, 10, 25, 0.8);
            border-right: 1px solid #444;
            backdrop-filter: blur(5px);
        }
        
        /* Input widget labels */
        [data-testid="stDateInput"] label, [data-testid="stSelectbox"] label {
            color: #ccc !important;
        }
        
        /* Input widget containers styling */
        [data-testid="stDateInput"] > div, [data-testid="stSelectbox"] > div {
             background-color: transparent;
        }

        [data-testid="stDateInput"] > div > div, [data-testid="stSelectbox"] > div > div {
            background-color: rgba(20, 20, 40, 0.7);
            border: 1px solid #555;
            color: #fff;
        }
        
        /* Input text color */
        [data-testid="stDateInput"] input, [data-testid="stSelectbox"] select {
             background-color: transparent;
             color: #FFFFFF !important;
        }
        
        /* Calendar day buttons */
        .stButton > button {
            border-radius: 8px;
            border: 1px solid #555;
            background-color: rgba(20, 20, 40, 0.7);
            color: #FFFFFF;
            height: 62px;
            font-size: 14px;
            backdrop-filter: blur(2px);
        }
        .stButton > button:hover {
            background-color: rgba(40, 40, 80, 0.9);
            border-color: #999;
        }

        /* Pulse animation for the moon emoji */
        @keyframes pulse {
            0% { transform: scale(1); text-shadow: 0 0 5px #fff; }
            50% { transform: scale(1.05); text-shadow: 0 0 20px #fff; }
            100% { transform: scale(1); text-shadow: 0 0 5px #fff; }
        }

        /* --- New CSS for Date Picker Popup --- */
        .react-datepicker {
            background-color: #0a0a19; /* Dark blue background */
            border: 1px solid #555;
            border-radius: 0.3rem;
            color: #fff;
        }
        .react-datepicker__header {
            background-color: rgba(20, 20, 40, 0.9);
            border-bottom: 1px solid #555;
        }
        .react-datepicker__current-month,
        .react-datepicker-time__header,
        .react-datepicker__day-name {
            color: #fff !important;
        }
        .react-datepicker__day {
            color: #fff;
        }
        .react-datepicker__day:hover {
            background-color: rgba(40, 40, 80, 0.9);
            border-radius: 50%;
        }
        .react-datepicker__day--selected,
        .react-datepicker__day--keyboard-selected {
            background-color: #5cceee;
            color: #000 !important;
            border-radius: 50%;
        }
        .react-datepicker__day--disabled {
            color: #777;
        }
        .react-datepicker__navigation-icon::before {
            border-color: #fff;
        }
        .react-datepicker__navigation:hover .react-datepicker__navigation-icon::before {
            border-color: #5cceee;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

# --- Moon Phase Calculation ---
def get_moon_phase_info(day):
    """
    Calculates more granular moon phase for a given day, returning an emoji and a descriptive name.
    The lunar cycle of ~28 days is divided into 14 phases of ~2 days each for better accuracy.
    """
    phase = moon.phase(day)
    if phase < 2:
        return "🌑", "New Moon"
    elif phase < 4:
        return "🌒", "Young Crescent"
    elif phase < 6:
        return "🌒", "Waxing Crescent"
    elif phase < 8:
        return "🌓", "First Quarter"
    elif phase < 10:
        return "🌔", "Waxing Gibbous"
    elif phase < 12:
        return "🌔", "Gibbous Moon"
    elif phase < 14:
        return "🌔", "Old Gibbous"
    elif phase < 16:
        return "🌕", "Full Moon"
    elif phase < 18:
        return "🌖", "Disseminating Moon"
    elif phase < 20:
        return "🌖", "Waning Gibbous"
    elif phase < 22:
        return "🌗", "Last Quarter"
    elif phase < 24:
        return "🌘", "Waning Crescent"
    elif phase < 26:
        return "🌘", "Old Crescent"
    else: # up to 28
        return "🌘", "Balsamic Moon"

def get_moon_illumination(day):
    """
    Calculates the approximate percentage of the moon that is illuminated.
    """
    phase = moon.phase(day)
    phase_angle = (phase / 28.0) * 2 * math.pi
    illumination = (1 - math.cos(phase_angle)) / 2
    return illumination * 100

# --- UI Components ---
def display_calendar(year, month):
    """
    Displays a calendar for the given year and month with moon phases.
    """
    st.header(f"{calendar.month_name[month]} {year}")

    cal = calendar.Calendar()
    month_days = cal.monthdatescalendar(year, month)

    selected_day = st.session_state.get("selected_day", date.today())
    emoji, phase_name = get_moon_phase_info(selected_day)
    illumination = get_moon_illumination(selected_day)

    st.markdown(
        f"""
        <div style="text-align: center; margin-bottom: 20px;">
            <div style="font-size: 100px; animation: pulse 2s infinite;">{emoji}</div>
            <div style="font-size: 24px; font-weight: bold; color: #FFFFFF;">{phase_name}</div>
            <div style="font-size: 18px; color: #aaa;">{selected_day.strftime('%A, %B %d, %Y')}</div>
            <div style="font-size: 20px; font-weight: 500; margin-top: 10px; color: #FFFFFF;">
                Illumination: <span style="color: #5cceee;">{illumination:.2f}%</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    header = [day for day in calendar.day_abbr]
    cols = st.columns(7)
    for col, day in zip(cols, header):
        col.markdown(f"<div style='text-align: center; font-weight: bold; color: #ccc;'>{day}</div>", unsafe_allow_html=True)

    for week in month_days:
        cols = st.columns(7)
        for i, day in enumerate(week):
            if day.month == month:
                emoji, _ = get_moon_phase_info(day)
                button_key = f"day-{day.strftime('%Y-%m-%d')}"
                if cols[i].button(f"{day.day}\n{emoji}", key=button_key, use_container_width=True):
                    st.session_state.selected_day = day
                    st.rerun()
            else:
                cols[i].markdown("<div style='height: 62px;'></div>", unsafe_allow_html=True)

# --- Main App ---
def main():
    """
    The main function to run the Streamlit app.
    """
    add_night_sky_background()

    st.title("Interactive Moon Phase Calendar")
    st.markdown("<p style='color: #ccc;'>Select a date to see the moon phase and illumination. Click on a day in the calendar for a quick view.</p>", unsafe_allow_html=True)

    if "selected_day" not in st.session_state:
        st.session_state.selected_day = date.today()

    with st.sidebar:
        st.header("Navigation")

        def update_from_date_input():
            st.session_state.selected_day = st.session_state.date_selector

        def update_from_selectors():
            new_day = st.session_state.selected_day.day
            new_month = st.session_state.month_selector
            new_year = st.session_state.year_selector
            _, max_days_in_month = calendar.monthrange(new_year, new_month)
            if new_day > max_days_in_month:
                new_day = max_days_in_month
            st.session_state.selected_day = date(new_year, new_month, new_day)

        selected_date = st.session_state.selected_day

        st.date_input(
            "Select a Date",
            value=selected_date,
            key="date_selector",
            on_change=update_from_date_input,
        )
        st.selectbox(
            "Year",
            range(selected_date.year - 50, selected_date.year + 51),
            index=50,
            key="year_selector",
            on_change=update_from_selectors,
        )
        st.selectbox(
            "Month",
            range(1, 13),
            format_func=lambda x: calendar.month_name[x],
            index=selected_date.month - 1,
            key="month_selector",
            on_change=update_from_selectors,
        )

    display_calendar(st.session_state.selected_day.year, st.session_state.selected_day.month)

        # --- Footer ---
    st.markdown(
        """
        <hr style="margin-top:50px; margin-bottom:10px;">
        <div style="text-align:center; font-size:16px; color:gray;">
            By <b>Pranava Harini P</b>
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
