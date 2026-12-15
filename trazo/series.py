"""One mono WAV and an equivalent event list for a numeric CSV column."""
import array
import csv
from io import BytesIO, StringIO
import math
import sys
import wave


def sonify(text, column):
    dialect = csv.Sniffer().sniff(text[:4096], delimiters=",;\t") if any(x in text.partition("\n")[0] for x in ",;\t") else csv.excel
    reader = csv.DictReader(StringIO(text.lstrip("\ufeff")), dialect=dialect)
    if not reader.fieldnames or reader.fieldnames.count(column)!=1:
        raise ValueError("Revisa el encabezado de la columna.")
    values = []
    for row in reader:
        if len(values) == 600 or None in row or row[column] is None:
            raise ValueError("Usa hasta 600 filas completas.")
        v = row[column].strip()
        number = None if not v else float(v.replace(",","."))
        if number is not None and (not math.isfinite(number) or abs(number)>1e100):
            raise ValueError("Usa números finitos dentro del rango.")
        values.append(number)
    real = [v for v in values if v is not None]
    if not real:
        raise ValueError("No hay valores numéricos.")
    lo,hi = min(real),max(real)
    rate = 22050
    samples = array.array("h")
    events = []
    for i,v in enumerate(values):
        tie = v is not None and i>0 and values[i-1] == v
        kind = "vacío" if v is None else ("cero" if v==0 else "valor")
        freq = 0 if v is None else 156 if v==0 else round(280*2**(1.55*(v-lo)/(hi-lo or 1)),2)
        events.append({"row":i+2,"value":v,"kind":kind,"tie":tie,"hz":freq,"time":i*.4})
        for j in range(int(rate*.4)):
            t = j/rate
            sound = math.sin(2*math.pi*freq*t)*min(t/.012,1,max(0,(.30-t)/.04))
            if tie and .315 < t < .365:
                sound += .6 * math.sin(2*math.pi*1120*t)*math.sin(math.pi*(t-.315)/.05)
            samples.append(int(sound*12500))
    if sys.byteorder == "big":
        samples.byteswap()
    buf = BytesIO()
    with wave.open(buf,"wb") as w:
        w.setparams((1,2,rate,0,"NONE","NONE"))
        w.writeframes(samples.tobytes())
    return buf.getvalue(), events
