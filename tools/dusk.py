# Вечірній шар обладнання відрендерено під рожевий захід; приводимо тон до холодних сутінків фону. Запускати один раз після layer.py. dusk.py <файл.webp> ...
import cv2,numpy as np,sys
for f in sys.argv[1:]:
    e=cv2.imread(f,-1); a=e[...,:3].astype(np.float32)/255; l=a@np.array([.11,.59,.3],np.float32); mx,mn=a.max(2),a.min(2)
    lit=np.clip((l-.62)/.2,0,1); vivid=np.clip(((mx-mn)/(mx+.02)-.50)/.2,0,1); w=(1-lit)*(1-vivid)     # лампи, світлодіоди й написи не чіпаємо
    q=cv2.GaussianBlur(a,(0,0),2); pink=np.clip(((q[...,0]+q[...,2])/2-q[...,1])/(q.max(2)+.02)/.09,0,1); w=(w*pink*pink*(3-2*pink))[...,None]     # лише рожеве світло заходу: освітлене лампами вже нейтральне, інакше воно зеленіє
    b=a*np.array([.99,1.10,.84],np.float32); g=(b@np.array([.11,.59,.3],np.float32))[...,None]; b=g+(b-g)*.72; o=a*(1-w)+b*w; o[...,1]=np.minimum(o[...,1],np.maximum(a[...,1],(o[...,0]+o[...,2])/2))     # не далі нейтрального
    cv2.imwrite(f,np.dstack([np.clip(o*255,0,255).round().astype(np.uint8),e[...,3]]),[cv2.IMWRITE_WEBP_QUALITY,90])
