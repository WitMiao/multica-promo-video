import sys,json,numpy as np,soundfile as sf,mlx.core as mx,os,re
sys.argv=[sys.argv[0]]+sys.argv[1:]
from mlx_audio.tts.utils import load_model
exec(open('audio/tts.py').read().split('m=load_model')[0].split('spk=')[0])
INS="用沉稳、自信、亲切的语气讲述，像高端科技产品宣传片的旁白，语速从容，咬字清晰，重音自然，不要夸张。"
m=load_model("mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-bf16")
L={l['id']:l for l in json.load(open('audio/lines.json'))}
os.makedirs('audio/takes/brand',exist_ok=True)
for id in sys.argv[1].split(','):
    for vi,v in enumerate(["Multica","Multika","Multi-ka","Mul-ti-ca"]):
        for k in range(3):
            mx.random.seed(1000+10*k+vi)
            r=list(m.generate_custom_voice(text=L[id]['zh'].replace('Multica',v),speaker='serena',language='chinese',instruct=INS,temperature=0.7,max_tokens=130))
            sf.write(f'audio/takes/brand/{id}_{vi}{k}.wav',np.concatenate([np.array(x.audio) for x in r]),r[0].sample_rate)
