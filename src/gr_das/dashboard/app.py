import time,streamlit as st,pandas as pd,plotly.express as px
from ..config import CSV_PATH
st.set_page_config(page_title='GR-DAS Live',layout='wide'); st.title('🏁 GR-DAS — Live Telemetry (Starter)')
while True:
    try:
        df=pd.read_csv(CSV_PATH)
        if not df.empty:
            c1,c2=st.columns(2); c1.plotly_chart(px.line(df.tail(2000),x='t',y=['speed_kph','rpm'],title='Speed/RPM'),use_container_width=True)
            c2.plotly_chart(px.line(df.tail(2000),x='t',y=['throttle','brake','steer_deg'],title='Controls'),use_container_width=True)
            st.plotly_chart(px.scatter(df.tail(4000),x='lat',y='lon',color='speed_kph',title='GPS Trace'),use_container_width=True)
        else: st.info('Waiting for telemetry...')
    except Exception: st.info('Waiting for telemetry...')
    time.sleep(1.0)
