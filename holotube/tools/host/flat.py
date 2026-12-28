import numpy as np
from scipy.ndimage import gaussian_filter,label
def bgfield(a):
    """smooth estimate of the backdrop: per row, blend the clean strips left and right"""
    h,w,_=a.shape;k=int(w*.1);L=np.median(a[:,:k],1);R=np.median(a[:,-k:],1)
    L=gaussian_filter(L,(h*.006,0));R=gaussian_filter(R,(h*.006,0));t=np.linspace(0,1,w)[None,:,None]
    return L[:,None]*(1-t)+R[:,None]*t
def flat(a,bg,hi=.985): return np.clip(a/np.maximum(bg,1)/hi,0,1)*255
