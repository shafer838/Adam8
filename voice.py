"""Records the narration for stories that don't have it yet. Run from the project folder: python3 voice.py [story-id ...]
Needs: pip install kokoro-onnx soundfile num2words, ffmpeg, and two model files (fetched once from GitHub into ~/kokoro).
Writes public/voice/<id>.mp3 and sets au (the file) and cue (start second of each caption) on the story."""
import json,os,re,subprocess,sys
import numpy as np
VOICE,SPEED='bf_emma',1.0
# how to say things the voice gets wrong: written form -> spoken form
SAY={'Adam8':'Adam ate','Epictetus':'Epic-teetus','Raskolnikov':'Rass-kol-nikoff','Quixote':'Kee-hoh-tay','Runnymede':'Runny-meed','Syene':'Sigh-ee-nee','Plato':'Play-toe','Gutenberg':'Gootenberg','Johann':'Yo-hann','Champollion':'Shom-polly-on','Guterres':'Goo-terresh','malum':'mah-lum','Fust':'Foost','Mainz':'Mynts','BC':'B C','AD':'A D','UN':'U N','US':'U S','Metres':'metres'}
def year(m):
    from num2words import num2words
    n=int(m.group());return num2words(n,to='year').replace('-',' ')
def num(n,to):
    from num2words import num2words
    return num2words(int(n),to=to).replace('-',' ')
def spoken(t):
    t=t.replace('’',"'").replace('“','').replace('”','')
    for w,s in SAY.items(): t=re.sub(rf'\b{re.escape(w)}\b',s,t)
    t=re.sub(r'£(\d[\d,]*(?:\.\d+)?)( (?:million|billion))?',r'\1\2 pounds',t);t=re.sub(r'\$(\d[\d,]*(?:\.\d+)?)( (?:million|billion))?',r'\1\2 dollars',t)
    t=re.sub(r'\b\d{4}(?= B C)',year,t)
    t=re.sub(r'\b(\d{1,2}) (January|February|March|April|May|June|July|August|September|October|November|December)\b',lambda m:'the '+num(m[1],'ordinal')+' of '+m[2],t)
    t=re.sub(r'(?<![\d,.])(1[1-9]\d\d|20[0-2]\d)(?!\d|,\d)(?=s?\b)(?! (?:B C|years|people|grains))',year,t)
    return re.sub(r'(?<=\d),(?=\d{3})','',t)
def main():
    home=os.path.expanduser('~/kokoro');os.makedirs(home,exist_ok=True)
    for f in('kokoro-v1.0.onnx','voices-v1.0.bin'):
        p=f'{home}/{f}'
        if not os.path.exists(p): subprocess.run(['curl','-sfL','-o',p+'.part','https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'+f],check=True);os.rename(p+'.part',p)
    from kokoro_onnx import Kokoro
    import soundfile as sf
    k=Kokoro(f'{home}/kokoro-v1.0.onnx',f'{home}/voices-v1.0.bin');P='public/stories.json';os.makedirs('public/voice',exist_ok=True)
    for x in json.load(open(P)):
        id=x['id']
        if (sys.argv[1:] and id not in sys.argv[1:]) or (not sys.argv[1:] and x.get('au') and os.path.exists('public/'+x['au'])): continue
        parts,cue,t,r=[],[],0,24000
        for i,c in enumerate(x['b']):
            cue.append(round(t,2))
            for s,gap in ([(x['h'].rstrip('.')+('' if x['h'][-1] in '?!' else '.'),.55)] if i==0 else [])+[(c,.6)]:
                a,r=k.create(spoken(s),voice=VOICE,speed=SPEED,lang='en-gb');a=np.concatenate([a,np.zeros(int(r*gap),a.dtype)]);parts.append(a);t+=len(a)/r
        w=f'/tmp/{id}.wav';sf.write(w,np.concatenate(parts),r)
        subprocess.run(['ffmpeg','-v','error','-y','-i',w,'-af','loudnorm=I=-17:TP=-1.5','-ar','24000','-ac','1','-b:a','56k',f'public/voice/{id}.mp3'],check=True)
        S=json.load(open(P));y=[z for z in S if z['id']==id][0];y['au']=f'voice/{id}.mp3';y['cue']=cue
        json.dump(S,open(P,'w'),ensure_ascii=False,indent=1);print(id,round(t,1),'s',flush=True)
if __name__=='__main__': main()
