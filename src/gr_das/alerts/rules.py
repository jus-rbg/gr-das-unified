def evaluate(row):
    out=[]
    if row.get('tyre_temp_fl',0)>100 or row.get('tyre_temp_fr',0)>100: out.append('Tyre front overheating')
    if row.get('brake',0)>90 and row.get('speed_kph',0)<20: out.append('Brake lock risk')
    if row.get('lat_g',0)>1.4: out.append('High lateral G')
    return out
