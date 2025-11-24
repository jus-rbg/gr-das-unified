import time, pandas as pd, socket

def replay_csv_to_udp(csv_path, host='127.0.0.1', port=5005, speed=10.0):
    df = pd.read_csv(csv_path)
    fields=['t','speed_kph','rpm','throttle','brake','gear','steer_deg','lat_g','lon_g','lat','lon','alt','tyre_temp_fl','tyre_temp_fr','tyre_temp_rl','tyre_temp_rr']
    sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    if 't' in df.columns:
        df=df.sort_values('t'); t0=df['t'].iloc[0]
        for _,row in df.iterrows():
            payload=",".join(str(row.get(k,0.0)) for k in fields).encode('utf-8')
            sock.sendto(payload,(host,port))
            time.sleep(max(0,(row['t']-t0)/speed)); t0=row['t']
