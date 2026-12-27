import OpenEXR, numpy as np
def read(p):
    """-> dict name -> HxWxC float32. Single-part or multi-part."""
    out={}
    with OpenEXR.File(p, separate_channels=True) as f:
        for part in f.parts:
            pn = part.header.get('name','')
            for k,ch in part.channels.items():
                key = k if (len(f.parts)==1 or k.startswith(str(pn))) else f"{pn}.{k}"
                out[key]=ch.pixels
    return out
def rgb(p):
    d=read(p); 
    return np.stack([d[c].astype(np.float32) for c in ('R','G','B')],-1)
