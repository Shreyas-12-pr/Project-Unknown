"""Rebuild demo outputs in runs/ without changing the shipped evidence."""
import sys,subprocess,json
from pathlib import Path
from stress import experiment
from evaluate import evaluate
from lab import read

def run(*args):
    subprocess.run([sys.executable,*args],check=True)

if __name__=='__main__':
    out=Path('runs')
    out.mkdir(exist_ok=True)
    run('-m','unittest')
    with (out/'shadows.txt').open('w',encoding='utf8') as f:
        subprocess.run([sys.executable,'ShadowSearch.py'],stdout=f,check=True)
    stress=experiment()
    commercial=evaluate(read('business.json')[0],stress)
    for name,obj in [('stress',stress),('commercial',commercial)]:
        (out/(name+'.json')).write_text(json.dumps(obj,indent=2),encoding='utf8')
    run('lab.py','sample.json','--challenge','challenge.json','--manual',*stress['selected'])
    print('Business decision:',commercial['decision'])
