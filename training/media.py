"""Offline feature extraction. One visible speaker per clip. No URL input."""
from pathlib import Path
import json, subprocess, cv2, numpy as np
import torch
import torch.nn.functional as F
from assets import network, digest, ASSETS

AUDIO_LEN=64600
RATE=16000
def command(args):
    p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=150)
    if p.returncode:raise ValueError("Decoder failed: "+p.stderr.decode(errors="replace")[-250:])
    return p.stdout

def decode(path,fps):
    path=Path(path).resolve()
    if not path.is_file() or path.suffix.lower() not in {".mp4",".webm",".mov"}:
        raise ValueError("Local MP4, WebM or MOV required")
    if not 0<path.stat().st_size<=30*1024*1024:raise ValueError("Limit 30 MiB")
    common=["-v","error","-protocol_whitelist","file","-format_whitelist","mov,matroska,webm"]
    info=json.loads(command(["ffprobe",*common,"-show_format","-show_streams","-of","json",str(path)]))
    vs=next(s for s in info["streams"] if s["codec_type"]=="video" and not s.get("disposition",{}).get("attached_pic"))
    width,height=vs["width"],vs["height"]
    dur=float(info["format"]["duration"])
    if not (0<dur<=30 and 0<width*height<=4096*2304):raise ValueError("Invalid duration or dimensions")
    base=["ffmpeg","-nostdin",*common,"-threads","2","-i",str(path),"-t","30"]
    # Nominal positions after resampling, not original packet timestamps.
    filt=f"fps={fps}:start_time=0,scale=560:560:force_original_aspect_ratio=decrease,pad=560:560:(ow-iw)/2:(oh-ih)/2"
    buf=command([*base,"-map","0:"+str(vs["index"]),"-vf",filt,"-pix_fmt","bgr24","-f","rawvideo","-"])
    frames=np.frombuffer(buf,np.uint8).reshape(-1,560,560,3)
    audio=np.zeros(0,np.float32)
    if any(s["codec_type"]=="audio" for s in info["streams"]):
        pcm=command([*base,"-map","0:a:0","-ac","1","-af","aresample=16000:async=1:first_pts=0","-ar","16000","-f","f32le","-"])
        audio=np.frombuffer(pcm,"<f4")
        if not np.isfinite(audio).all():raise ValueError("Invalid audio")
    return frames,audio,[dur,width,height,path.stat().st_size*8/dur]

def face_samples(frames,fps):
    haar=cv2.CascadeClassifier(cv2.data.haarcascades+"haarcascade_frontalface_default.xml")
    faces,ts,sharp=[],[],[]
    multi=0
    for i,frame in enumerate(frames):
        gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
        found=haar.detectMultiScale(gray,1.12,5,minSize=(52,52))
        if len(found)!=1:
            multi+=int(len(found)>1)
            continue
        x,y,w,h=map(int,found[0])
        d=int(.14*w)
        crop=frame[max(y-d,0):y+h+d,max(x-d,0):x+w+d]
        rgb=cv2.cvtColor(cv2.resize(crop,(256,256)),cv2.COLOR_BGR2RGB)
        sharp.append(float(cv2.Laplacian(cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY),cv2.CV_32F).var()))
        faces.append(rgb)
        ts.append(i/fps)
    if len(faces)<2:return [],[],None, multi
    q=.5*len(faces)/len(frames)+.5*min(1.,np.median(sharp)/160.)
    return np.array(faces),ts,float(q),multi

def sound_samples(signal):
    segments,starts,valid,qualities=[],[],[],[]
    if len(signal)<RATE:return [],[],[],None
    for i in range(0,len(signal),2*RATE):
        a=signal[i:i+AUDIO_LEN]
        if len(a)<RATE:break
        level=np.mean(a[:len(a)//320*320].reshape(-1,320)**2,axis=1)
        frac=float(np.mean(level>1e-5))
        if frac>.15:
            qualities.append(.5*frac+.5*(1-min(1.,float(np.mean(abs(a)>=.995))/.02)))
            segments.append(np.resize(a,AUDIO_LEN))
            starts.append(i/RATE);valid.append(len(a))
        if i+AUDIO_LEN>=len(signal):break
    return np.asarray(segments,dtype=np.float32),starts,valid,float(np.mean(qualities)) if qualities else None

def tensor(a,visual,device):
    t=torch.from_numpy(np.ascontiguousarray(a)).to(device).float()
    return t.permute(0,3,1,2)/127.5-1 if visual else t

def forward(model,x,visual):
    if visual:
        pred,feat=model(x)
        return pred[:,1]-pred[:,0],feat.mean((2,3))
    feat,pred=model(x)
    return pred[:,0]-pred[:,1],feat

def batch_predict(net,a,visual,batch,device):
    logits,features=[],[]
    with torch.inference_mode():
        for i in range(0,len(a),batch):
            z,e=forward(net,tensor(a[i:i+batch],visual,device),visual)
            logits.extend(z.float().cpu().tolist())
            features.append(e.float().cpu().numpy())
    if not np.isfinite(logits).all():raise ArithmeticError("Invalid network outputs")
    return np.asarray(logits),np.concatenate(features)

def heatmap(net,face,device,out):
    # Only the last convolutional map and classifier require a graph.
    with torch.no_grad():feat=net.features(tensor(face[None],True,device))
    act=feat.detach().relu().requires_grad_(True)
    pred=net.last_linear(F.adaptive_avg_pool2d(act,1).flatten(1))
    target=int(pred[0,1]>=pred[0,0])
    grad=torch.autograd.grad(pred[0,target]-pred[0,1-target],act)[0]
    cam=(grad.mean((2,3),keepdim=True)*act).sum(1).relu()[0].cpu().detach().numpy()
    if cam.max()-cam.min()<1e-9:return None
    grid=cv2.resize((255*(cam-cam.min())/(cam.max()-cam.min())).astype(np.uint8),(256,256))
    color=cv2.applyColorMap(grid,cv2.COLORMAP_INFERNO)
    overlay=cv2.addWeighted(cv2.cvtColor(face,cv2.COLOR_RGB2BGR),.6,color,.4,0)
    for name,rgb in [('gradcam.png',overlay),('intensity.png',grid)]:
        (out/name).write_bytes(cv2.imencode('.png',rgb)[1].tobytes())
    import base64
    return base64.b64encode((out/'gradcam.png').read_bytes()).decode('ascii')

def occlude(net,wave,n,z,device,offset,batch):
    windows=[]
    for j in range(0,n-3199,1600):
        a=wave[:n].copy()
        a[j:j+3200]*=1-np.hanning(3200)
        windows.append(np.resize(a,AUDIO_LEN))
    scores,_=batch_predict(net,np.stack(windows),False,batch,device)
    return [dict(start_ms=round(offset*1000)+100*k,end_ms=round(offset*1000)+100*k+200,
                 delta=round(float(z-t),6)) for k,t in enumerate(scores)]

def fingerprint(fps):
    raw="eng03.44.haar.pad14.quality1.energy1.mean:"+str(fps)+":"+str(ASSETS)
    import hashlib
    return hashlib.sha256(raw.encode()).hexdigest()

class Runner:
    def __init__(self,args):
        self.device=("cuda" if torch.cuda.is_available() else "cpu") if args.device=="auto" else args.device
        self.args=args
        self.nets={}
    def process(self,path,out,explain=False,cache=False):
        args=self.args
        frames,wav,meta=decode(path,args.fps)
        faces,vt,qv,multi=face_samples(frames,args.fps)
        waves,at,n,qa=sound_samples(wav)
        del frames,wav
        out.mkdir(exist_ok=True,parents=True)
        record=dict(schema="eng03.clip.4.4",pipeline_id=fingerprint(args.fps),sha256=digest(path),
            duration=meta[0],fps=args.fps,device=self.device,multiple_face_frames=multi,
            video=None,audio=None,sync_valid=False,p1=None,model=None,scope="uncalibrated",xai={})
        arrays=dict(metadata=np.array(meta))
        for visual,data,ts,q,key in [(True,faces,vt,qv,"video"),(False,waves,at,qa,"audio")]:
            if not len(data):continue
            if visual not in self.nets:self.nets[visual]=network(args.models,visual)
            net=self.nets[visual].to(self.device)
            try:
                z,features=batch_predict(net,data,visual,args.batch,self.device)
                peak=int(np.argmax(z))
                record[key]=dict(logit=float(np.mean(z)),quality=q,times_ms=[round(t*1000) for t in ts],
                    logits=z.tolist(),feature_dim=features.shape[1],peak=peak,
                    model="Xception" if visual else "AASIST-L")
                if not visual:record[key]["valid_samples"]=n
                arrays[key+"_embeddings"]=features
                if cache:arrays[key+"_samples"]=data
                if explain and visual:
                    record["xai"]["gradcam_target"]="FAKE" if z[peak]>=0 else "REAL"
                    record["xai"]["gradcam_png"]=heatmap(net,data[peak],self.device,out)
                if explain and not visual:
                    record["xai"]["occlusion"]=occlude(net,data[peak],n[peak],z[peak],self.device,ts[peak],args.batch)
            finally:
                net.cpu()
                if self.device.startswith("cuda"):torch.cuda.empty_cache()
        v,a=record["video"],record["audio"]
        record["mode"]="B3" if v and a else "B1" if v else "B2" if a else "NONE"
        if cache:np.savez_compressed(out/"features.npz",**arrays)
        return record

