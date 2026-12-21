import sys, subprocess, json, numpy as np, cv2
src, model, out = sys.argv[1:4]
W,H=960,540; FPS=2
p=subprocess.Popen(["ffmpeg","-v","error","-i",src,"-vf",f"fps={FPS},scale={W}:{H}","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
det=cv2.FaceDetectorYN.create(model,"",(W,H),0.6)
res=[];i=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    img=np.frombuffer(b,np.uint8).reshape(H,W,3)
    _,f=det.detect(img); t=i/FPS; i+=1
    if f is None or not len(f): res.append([t,None]); continue
    r=max(f,key=lambda r:r[2]*r[3])
    ey=(r[5]+r[7])/2; ny=r[9]; my=(r[11]+r[13])/2
    pitch=(ny-ey)/max(my-ny,1e-3)          # smaller when head tips down
    res.append([t,round(float(pitch),3),round(float(r[14]),3)])
json.dump(res,open(out,"w"))
print(len(res))
