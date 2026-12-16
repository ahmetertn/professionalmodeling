"""Write reflection bands on one complete, untrimmed 3DM surface in UV space."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
import rhino3dm as r


def zebra(surface, width, height, eye, bands):
    eye = np.asarray(eye,dtype=float)
    if not np.isfinite(eye).all() or np.linalg.norm(eye) < 1e-12:
        raise ValueError("Invalid view direction")
    eye /= np.linalg.norm(eye)
    u, v = [np.linspace(surface.Domain(i).T0,surface.Domain(i).T1,n)
            for i,n in enumerate((width,height))]
    normals = np.array([[(n.X,n.Y,n.Z) for n in
                          (surface.NormalAt(x,y) for x in u)] for y in v[::-1]])
    mag = np.linalg.norm(normals,axis=2)
    if not np.isfinite(mag).all() or mag.min() < 1e-8:
        raise ValueError("Singular or non-finite surface sample")
    normals /= mag[:,:,None]
    ray = 2*(normals@eye)[:,:,None]*normals-eye
    # Tilt the stripe field so both principal directions contribute.
    phase = (ray @ np.array([.8,.48,.36])) * (np.pi*bands)
    return Image.fromarray(np.where(np.sin(phase)>=0,238,27).astype("uint8"))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model",type=Path)
    p.add_argument("image",type=Path)
    p.add_argument("--index",type=int,default=0,help="Zero-based 3DM object index")
    p.add_argument("--view",type=float,nargs=3,default=[1,1,1])
    p.add_argument("--bands",type=int,default=14)
    a=p.parse_args()
    if a.image.exists() or a.image.suffix.lower()!=".png" or not 1<=a.bands<=60:
        p.error("Choose a new PNG name and 1 to 60 bands")
    doc=r.File3dm.Read(str(a.model))
    if not doc or not 0<=a.index<len(doc.Objects):
        p.error("Missing object")
    surface=doc.Objects[a.index].Geometry
    if not isinstance(surface,r.Surface) or not surface.IsValid:
        p.error("Use a valid standalone surface, such as sidewall.py output")
    image=zebra(surface,960,280,a.view,a.bands)
    with a.image.open("xb") as out:
        image.save(out,format="PNG")


if __name__=="__main__":
    main()
