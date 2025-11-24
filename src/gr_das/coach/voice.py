import pyttsx3

def say(text:str):
    try:
        eng=pyttsx3.init(); eng.setProperty('rate',180); eng.say(text); eng.runAndWait()
    except Exception:
        pass

def coach_cues(row:dict):
    cues=[]
    if row.get('brake',0)<5 and row.get('lat_g',0)>0.9: cues.append('Brake earlier next corner.')
    if row.get('tyre_temp_fl',0)>95: cues.append('Front left tyre hot. Adjust entry speed.')
    if row.get('throttle',0)<10 and row.get('rpm',0)>7000: cues.append('Short-shift to reduce wheelspin.')
    for c in cues: say(c)
