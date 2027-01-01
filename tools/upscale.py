# Відновлення деталей (Real-ESRGAN x4plus) для основи всіх сцен: hi-sun.png і hi-night.png, 2688×1512.
# Кожна смуга зображення рахується окремим процесом на одному ядрі, разом близько трьох хвилин на чотирьох ядрах.
# upscale.py <RealESRGAN_x4plus.pth>   (ваги: github.com/xinntao/Real-ESRGAN/releases/tag/v0.1.0)
import sys,cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
T,P=192,12
def band(a):
    import torch; from spandrel import ModelLoader
    w,f,y,x1=a; torch.set_num_threads(1); net=ModelLoader(device='cpu').load_from_file(w).model.eval(); i=cv2.imread(f)[:,:x1]; H,W=i.shape[:2]; h=min(T,H-y); out=np.zeros((h*4,W*4,3),np.float32)
    with torch.inference_mode():
        for x in range(0,W,T):
            ya,xa=max(0,y-P),max(0,x-P); p=i[ya:y+T+P,xa:x+T+P,::-1].copy(); q=net(torch.from_numpy(p).permute(2,0,1)[None].float()/255)[0].permute(1,2,0).numpy(); k=min(T,W-x)
            out[:,x*4:(x+k)*4]=q[(y-ya)*4:(y-ya+h)*4,(x-xa)*4:(x-xa+k)*4]
    return np.clip(out[...,::-1]*255,0,255)
def clean(i):
    """Квадратний дефект вихідного зображення на воді біля берега закриваємо сусідньою водою."""
    i=i.astype(np.float32); m=np.zeros(i.shape[:2],np.float32); cv2.ellipse(m,(1423,1224),(21,17),0,0,360,1,-1); m=cv2.GaussianBlur(m,(0,0),3)[...,None]; return (i*(1-m)+np.roll(i,36,0)*m).round().astype(np.uint8)
if __name__=='__main__':
    w=sys.argv[1]; J=[(w,'source-summer-day.jpg',y,1344) for y in range(0,756,T)]+[(w,'scene-night-base.png',y,396) for y in(0,T)]
    with ProcessPoolExecutor(4,mp_context=get_context('spawn')) as e: R=list(e.map(band,J))
    half=lambda v:cv2.resize(np.vstack(v),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    s=half(R[:4]); cv2.imwrite('hi-sun.png',clean(s))
    # нічна основа (nosun.py) відрізняється лише лівим верхнім кутом
    n=half(R[4:])[:768,:768]; m=np.ones((768,768),np.float32); m[:,-60:]*=np.linspace(1,0,60,dtype=np.float32); m[-40:]*=np.linspace(1,0,40,dtype=np.float32)[:,None]; m=m[...,None]
    s[:768,:768]=s[:768,:768]*(1-m)+n*m; cv2.imwrite('hi-night.png',clean(s))
