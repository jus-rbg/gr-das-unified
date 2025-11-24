import _bootstrap  # noqa: F401

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from gr_das.config import BASE_DIR, CSV_PATH
from gr_das.exporter import export_session
from gr_das.process import (
    best_lap_and_delta,
    define_sectors,
    rolling_extrema,
    summarise_window,
)

THEME_PATH = BASE_DIR / 'theme.css'
BRANDING_PATH = BASE_DIR / 'branding.json'
BRANDING_ASSETS = BASE_DIR / 'assets' / 'team_stein'

THEME_CSS = THEME_PATH.read_text() if THEME_PATH.exists() else ''
try:
    BRANDING = json.loads(BRANDING_PATH.read_text()) if BRANDING_PATH.exists() else {}
except Exception:
    BRANDING = {}

TEAM_NAME = BRANDING.get('team_name', 'Team Stein')
CREDITS = BRANDING.get('credits', [])
HEADER_CREDITS = ' · '.join(credit.replace('Lead Engineers: ', '') for credit in CREDITS) or 'Team Stein Performance Engineering'
HEADER_TEXT = f"🏁 {TEAM_NAME} — Lead Engineers: {HEADER_CREDITS}"

st.set_page_config(page_title=f"{TEAM_NAME} — GR-DAS Mega", layout='wide')
if THEME_CSS:
    st.markdown(f"<style>{THEME_CSS}</style>", unsafe_allow_html=True)

st.markdown(f"<div class='team-stein-header'>{HEADER_TEXT}</div>", unsafe_allow_html=True)

with st.sidebar:
    st.title('Control')
    page = st.radio('Page', ['Live', 'Sectors', 'Strategy (demo)', 'Replay/Export'])
    st.caption('Status: ✅ Ready · API: http://127.0.0.1:8080 · Model: OnlineTrainer')


@st.cache_data(ttl=2.0, show_spinner=False)
def load_df() -> pd.DataFrame:
    try:
        return pd.read_csv(CSV_PATH)
    except Exception:
        return pd.DataFrame()


df = load_df()

if page == 'Live':
    st.title('Live Telemetry')
    if not df.empty:
        summary = summarise_window(df.tail(5000))
        m1, m2, m3, m4 = st.columns(4)
        m1.metric('Top speed (km/h)', f"{summary.top_speed:.1f}")
        m2.metric('Avg speed (km/h)', f"{summary.avg_speed:.1f}")
        m3.metric('Throttle mean (%)', f"{summary.mean_throttle:.1f}")
        m4.metric('95th brake (%)', f"{summary.brake_usage:.1f}")

        window = df.tail(2000)
        c1, c2 = st.columns(2)
        c1.plotly_chart(
            px.line(window, x='t', y=['speed_kph', 'rpm'], title='Speed / RPM'),
            use_container_width=True,
        )
        c2.plotly_chart(
            px.line(window, x='t', y=['throttle', 'brake', 'steer_deg'], title='Control Inputs'),
            use_container_width=True,
        )

        ext = rolling_extrema(window, window=200)
        if not ext.empty and {'t', 'speed_kph'}.issubset(ext.columns):
            fig = go.Figure()
            fig.add_trace(
                go.Scatter(
                    x=ext['t'],
                    y=ext['speed_kph'],
                    mode='lines',
                    name='Speed',
                )
            )
            if 'speed_kph_max' in ext:
                fig.add_trace(
                    go.Scatter(
                        x=ext['t'],
                        y=ext['speed_kph_max'],
                        mode='lines',
                        name='Rolling max',
                        line=dict(dash='dash'),
                    )
                )
            if 'speed_kph_min' in ext:
                fig.add_trace(
                    go.Scatter(
                        x=ext['t'],
                        y=ext['speed_kph_min'],
                        mode='lines',
                        name='Rolling min',
                        line=dict(dash='dot'),
                    )
                )
            fig.update_layout(
                title='Speed envelope (rolling window)',
                xaxis_title='t',
                yaxis_title='km/h',
            )
            st.plotly_chart(fig, use_container_width=True)

        st.plotly_chart(
            px.scatter(
                df.tail(4000),
                x='lat',
                y='lon',
                color='speed_kph',
                title='GPS Trace (speed coloured)',
            ),
            use_container_width=True,
        )
        st.caption(f"Samples: {len(df)} · Last timestamp: {df['t'].max():.2f}")
    else:
        st.info('Waiting for telemetry...')
elif page == 'Sectors':
    st.title('Sectors & Delta-to-Optimal')
    if not df.empty:
        df2 = define_sectors(df)
        df3 = best_lap_and_delta(df2)
        st.plotly_chart(
            px.line(
                df3.tail(4000),
                x='t',
                y='delta_opt',
                color='sector',
                title='Delta-to-Optimal by Sector',
            ),
            use_container_width=True,
        )
        sector_speed = df2.groupby('sector')['speed_kph'].mean().reset_index()
        st.plotly_chart(
            px.bar(sector_speed, x='sector', y='speed_kph', title='Avg Sector Speed'),
            use_container_width=True,
        )
    else:
        st.info('Need data to compute sectors.')
elif page == 'Strategy (demo)':
    st.title('Strategy — Demo')
    st.write('Use the separate What-If page for deeper scenario simulations.')
elif page == 'Replay/Export':
    st.title('Replay & Export')
    if st.button('Export current session bundle'):
        out = export_session(branding_path=BRANDING_PATH)
        st.success(f'Exported to {out}')
        if BRANDING_ASSETS.exists():
            st.info('Branding assets copied alongside the bundle summary.')
    st.write('To replay: `python -m gr_das.replay.player <csv>` to UDP.')

st.markdown("<div class='team-stein-footer'>© Team Stein — GR-DAS Unified Suite</div>", unsafe_allow_html=True)
