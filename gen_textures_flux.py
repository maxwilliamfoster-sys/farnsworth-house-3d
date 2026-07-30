#!/usr/bin/env python3
"""Generate Farnsworth House textures via local ComfyUI + FLUX.1 schnell. Stdlib only."""
import json, time, urllib.request, urllib.error, shutil, os
HOST="http://127.0.0.1:8188"; CKPT="flux1-schnell-fp8.safetensors"
OUT_DIR=r"C:\Users\maxwi\ComfyUI-Shared\output"
PROJ=r"C:\Users\maxwi\Desktop\Farnsworth3D\textures"; os.makedirs(PROJ,exist_ok=True)
TEXTURES=[
 ("travertine",401,"flat seamless tileable texture of polished cream travertine limestone floor slab, subtle horizontal veining and fine pores, warm ivory beige, straight-on orthographic top-down flat lay, even flat studio lighting, no perspective, no vignette, no gradient, ultra sharp high detail 4k PBR albedo, no people, no text"),
 ("wood",402,"flat seamless tileable texture of pale golden primavera wood veneer panelling, fine straight vertical grain, warm light blonde timber, straight-on orthographic elevation filling the frame, even flat lighting, no perspective, no vignette, sharp 4k PBR albedo, no people, no text"),
 ("grass",403,"flat seamless tileable texture of neat healthy green lawn grass, top-down orthographic aerial view, even flat natural daylight, uniform, no perspective, no vignette, sharp 4k, no people, no text"),
]
def post(p,pl):
    r=urllib.request.Request(HOST+p,data=json.dumps(pl).encode(),headers={"Content-Type":"application/json"})
    return json.loads(urllib.request.urlopen(r,timeout=30).read())
def get(p): return json.loads(urllib.request.urlopen(HOST+p,timeout=30).read())
def wf(pfx,seed,pos):
    return {"4":{"class_type":"CheckpointLoaderSimple","inputs":{"ckpt_name":CKPT}},
     "5":{"class_type":"EmptySD3LatentImage","inputs":{"width":1024,"height":1024,"batch_size":1}},
     "6":{"class_type":"CLIPTextEncode","inputs":{"text":pos,"clip":["4",1]}},
     "7":{"class_type":"CLIPTextEncode","inputs":{"text":"","clip":["4",1]}},
     "3":{"class_type":"KSampler","inputs":{"seed":seed,"steps":4,"cfg":1.0,"sampler_name":"euler","scheduler":"simple","denoise":1.0,"model":["4",0],"positive":["6",0],"negative":["7",0],"latent_image":["5",0]}},
     "8":{"class_type":"VAEDecode","inputs":{"samples":["3",0],"vae":["4",2]}},
     "9":{"class_type":"SaveImage","inputs":{"filename_prefix":"farns_"+pfx,"images":["8",0]}}}
def gen(n,s,p):
    print(f"[{n}] queuing...",flush=True); pid=post("/prompt",{"prompt":wf(n,s,p)})["prompt_id"]
    for _ in range(300):
        time.sleep(2); h=get(f"/history/{pid}")
        if pid in h:
            im=h[pid].get("outputs",{}).get("9",{}).get("images",[])
            if im:
                src=os.path.join(OUT_DIR,im[0].get("subfolder",""),im[0]["filename"])
                shutil.copyfile(src,os.path.join(PROJ,n+".png")); print(f"[{n}] DONE",flush=True); return True
    print(f"[{n}] TIMEOUT",flush=True); return False
if __name__=="__main__":
    ok=0
    for n,s,p in TEXTURES:
        try:
            if gen(n,s,p): ok+=1
        except urllib.error.URLError as e: print(f"[{n}] ERR {e}",flush=True)
    print(f"Completed {ok}/{len(TEXTURES)}",flush=True)
