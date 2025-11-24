import streamlit as st, numpy as np, pandas as pd
from gr_das.ai.scenario import ScenarioConfig, run_monte_carlo
st.set_page_config(page_title='What-If',layout='wide'); st.title('🧪 What-If: Scenarios & Strategy')
laps=st.slider('Stint laps',5,40,15); weather=st.selectbox('Weather',['clear','hot','wet']); scp=st.slider('Safety car prob',0.0,0.2,0.05,0.01)
cfg=ScenarioConfig(laps=laps,weather=weather,safety_car_prob=scp); samples=run_monte_carlo(2000,cfg)
st.metric('Lap time mean (s)', f"{np.mean(samples):.2f}"); st.metric('P90 (s)', f"{np.percentile(samples,90):.2f}")
st.line_chart(pd.Series(samples))
