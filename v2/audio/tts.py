import sys,json,numpy as np,soundfile as sf,mlx.core as mx,os,time
from mlx_audio.tts.utils import load_model
spk=sys.argv[1]; takes=int(sys.argv[2]); only=sys.argv[3].split(',') if len(sys.argv)>3 else None
INS={"serena":"用沉稳、自信、亲切的语气讲述，像高端科技产品宣传片的旁白，语速从容，咬字清晰，重音自然，不要夸张。",
"uncle_fu":"用沉稳、自信、有温度的语气讲述，像高端科技产品宣传片的旁白，语速从容偏快，咬字清晰，不要夸张。",
"vivian":"用自信、明快、知性的语气讲述，像高端科技产品宣传片的旁白，咬字清晰。"}
m=load_model("mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-bf16")
print("speakers",m.get_supported_speakers() if hasattr(m,'get_supported_speakers') else '')
L=json.load(open('audio/lines.json')); os.makedirs(f'audio/takes/{spk}',exist_ok=True)
for l in L:
    if only and l['id'] not in only: continue
    for k in range(takes):
        mx.random.seed(100*k+int(l['id'][1:])); t=time.time()
        r=[x for x in m.generate_custom_voice(text=l.get('say',l['zh']),speaker=spk,language='chinese',instruct=INS[spk],temperature=0.7,max_tokens=400)]
        a=np.concatenate([np.array(x.audio) for x in r]); sf.write(f'audio/takes/{spk}/{l["id"]}_{k}.wav',a,r[0].sample_rate)
        print(l['id'],k,round(len(a)/r[0].sample_rate,2),'s gen',round(time.time()-t,1),flush=True)
