# extra calm takes: retake.py L06,L08 n  -> audio/takes/calm/<id>_<variant><k>.wav
import sys,json,numpy as np,soundfile as sf,mlx.core as mx,os
from mlx_audio.tts.utils import load_model
INS=["用沉稳、自信、亲切的语气讲述，像高端科技产品宣传片的旁白，语速从容，咬字清晰，重音自然，不要夸张。",
"用沉稳、平静的语气讲述，像纪录片旁白，音高平稳偏低，语速从容，不要兴奋，不要上扬，句中不要大口换气。"]
SAY={"L08":["做完，结果回到同一个任务里，等你验收。","做完结果回到同一个任务里，等你验收。"]}
L={l['id']:l for l in json.load(open('audio/lines.json'))}
m=load_model("mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-bf16"); os.makedirs('audio/takes/calm',exist_ok=True)
for id in sys.argv[1].split(','):
    for v,ins in enumerate(INS):
        for k in range(int(sys.argv[2])):
            mx.random.seed(7000+100*k+10*v+int(id[1:]))
            r=list(m.generate_custom_voice(text=SAY.get(id,[L[id]['zh']])[0],speaker='serena',language='chinese',instruct=ins,temperature=0.6,max_tokens=200))
            a=np.concatenate([np.array(x.audio) for x in r]); sf.write(f'audio/takes/calm/{id}_{v}{k}.wav',a,r[0].sample_rate)
        print(id,v,flush=True)
