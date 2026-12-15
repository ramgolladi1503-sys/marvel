from pathlib import Path
import numpy as np,wave,json
R=Path(__file__).resolve().parents[1];A=R/'audio';A.mkdir(exist_ok=True);rng=np.random.default_rng(7231);sr=22050;duration=12;N=sr*duration;t=np.arange(N)/sr;freq=np.fft.rfftfreq(N,1/sr)
def noise(lo,hi,seed):
 r=np.random.default_rng(seed);sp=np.fft.rfft(r.normal(size=N));response=(1-np.exp(-(freq/max(lo,1))**4))*np.exp(-(freq/hi)**2);z=np.fft.irfft(sp*response,n=N);return z/(np.max(np.abs(z))+1e-9)
items=[('cave_air',35,290,.035),('workshop_vent',45,550,.04),('coast_air',45,900,.04),('city_air',50,650,.035),('titan_air',28,250,.03),('field_air',35,400,.03),('lake_air',65,1400,.027)]
for i,(name,lo,hi,amp) in enumerate(items):
 z=noise(lo,hi,i+123)*amp
 if name=='workshop_vent':z+=.008*np.sin(2*np.pi*60*t)+.004*np.sin(2*np.pi*120*t)
 if name in ['coast_air','lake_air']:z*=.65+.25*np.sin(2*np.pi*t/4)+.1*np.sin(2*np.pi*t/6)
 with wave.open(str(A/(name+'.wav')),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(z,-1,1)*32767).astype('<i2').tobytes())
map0={'afghanistan_cave':'cave_air','stark_workshop':'workshop_vent','malibu_house':'coast_air','new_york_2012':'city_air','titan':'titan_air','avengers_compound':'field_air','avengers_compound_ruined':'field_air','stark_lakeside_cabin':'lake_air'}
p=json.loads((R/'data/R11_pilot_shots.json').read_text())['shots'];(R/'data/R10_pilot_audio.json').write_text(json.dumps({'status':'ORIGINAL_NONMUSICAL_AMBIENCE_STUDIES_NOT_MIX_APPROVED','format':'12 seconds mono PCM WAV / 22.05kHz; periodic synthesis','default':'off; no film audio; audition only','cues':[{'shot':s['id'],'file':'audio/'+map0[s['asset']]+'.wav','volume':'quiet','review':'listen before runtime integration'} for s in p]},indent=2))
