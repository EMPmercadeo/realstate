import numpy as np, cv2
def lut_curve():
    x = np.linspace(0,1,256)
    # S-curve suave + techo de altas luces
    y = x + 0.10*np.sin(2*np.pi*(x-0.5))*(x*(1-x))*4*0.9
    y = np.clip(y,0,1)
    y = 1-(1-y)**1.0
    return (y*255).astype(np.float32)
CURVE = lut_curve()
def grade(rgb):
    """rgb uint8 HxWx3 -> uint8 con verdes menos chillones, menos exposición y tono cálido."""
    f = rgb.astype(np.float32)/255.0
    hsv = cv2.cvtColor(f, cv2.COLOR_RGB2HSV)  # H 0-360, S,V 0-1
    h, s, v = hsv[...,0], hsv[...,1], hsv[...,2]
    # máscara de verdes-amarillos (pasto): 55-130 grados
    m = np.clip(1-np.abs(h-88)/42,0,1)**0.8 * np.clip((s-0.15)/0.25,0,1)
    h2 = h + m*10              # del lima hacia verde
    s2 = s*(1-0.30*m)          # menos saturado
    v2 = v*(1-0.22*m)          # más oscuro
    hsv2 = np.stack([h2,s2,v2],-1)
    f = cv2.cvtColor(hsv2.astype(np.float32), cv2.COLOR_HSV2RGB)
    # exposición y contraste
    f = np.clip(f*0.93,0,1)
    f = CURVE[np.clip((f*255),0,255).astype(np.uint8)]/255.0
    # cálido en luces, levemente frío en sombras
    lum = (0.299*f[...,0]+0.587*f[...,1]+0.114*f[...,2])[...,None]
    warm = np.array([1.04,1.0,0.93],np.float32); cool = np.array([0.97,1.0,1.04],np.float32)
    f = f*(cool+(warm-cool)*lum)
    # cielo blanco: un toque de azul arriba
    return np.clip(f*255,0,255).astype(np.uint8)
if __name__=='__main__':
    import sys
    from PIL import Image
    for fn in sys.argv[1:]:
        a = np.asarray(Image.open(fn).convert('RGB'))
        b = grade(a)
        Image.fromarray(np.concatenate([a[::2,::2],b[::2,::2]],1)).save(fn.replace('.jpg','_g.jpg'),quality=85)
