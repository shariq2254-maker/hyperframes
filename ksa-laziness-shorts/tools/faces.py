import sys, subprocess, json, numpy as np, cv2
src, model, out = sys.argv[1:4]
W,H=960,540
p=subprocess.Popen(["ffmpeg","-v","error","-i",src,"-vf",f"fps=1,scale={W}:{H}","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
det=cv2.FaceDetectorYN.create(model,"",(W,H),0.7)
res=[];t=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    img=np.frombuffer(b,np.uint8).reshape(H,W,3)
    _,f=det.detect(img)
    if f is not None and len(f):
        r=max(f,key=lambda r:r[2]*r[3])
        x,y,w,h=r[:4]; ex=(r[4]+r[6])/2; ey=(r[5]+r[7])/2
        res.append([t,round(float((x+w/2)/W),4),round(float(ey/H),4),round(float(w/W),4),round(float(ex/W),4)])
    else: res.append([t,None,None,None,None])
    t+=1
json.dump(res,open(out,"w"))
ok=[r for r in res if r[1] is not None]
print(len(res),"frames",len(ok),"faces")
a=np.array([r[1:] for r in ok])
print("faceX / eyeY / faceW pct5,50,95:"); print(np.percentile(a,[5,50,95],axis=0))
