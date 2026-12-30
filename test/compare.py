#!/usr/bin/env python3
"""Compare recomp frames (r_*.png) vs Mesen oracle frames (m*.png or m*.bin) for GQ2.
Two emulators use different NES master palettes (index->RGB), so identical output still
differs in raw RGB. We therefore learn the global recomp->mesen colour map across all
matched frames (each recomp colour maps 1:1 to a mesen colour when the recomp is
correct) and report the PALETTE-NORMALISED diff: pixels that still differ after
remapping are REAL structural/positional differences (a bug, or free-running drift).
Raw diff is shown alongside. Per-16-row band breakdown localises issues.
Usage: python3 test/compare.py RECOMP_DIR MESEN_DIR OUT_DIR
"""
import sys, os, re, glob, struct
from collections import Counter, defaultdict
from PIL import Image, ImageDraw

def frames(d, pat):
    out = {}
    for p in glob.glob(os.path.join(d, pat)):
        m = re.search(r"(\d+)\.(png|bin)$", os.path.basename(p))
        if m: out[int(m.group(1))] = p
    return out

def load_png(p):
    im = Image.open(p).convert("RGB")
    return im.resize((256,240)) if im.size != (256,240) else im

def load_raw(p):
    b = open(p,"rb").read(); W,H = struct.unpack("<HH", b[:4])
    im = Image.frombytes("RGB",(W,H),b[4:4+W*H*3])
    return im.resize((256,240)) if im.size != (256,240) else im

def load_m(p):
    return load_raw(p) if p.endswith(".bin") else load_png(p)

def band_diff(ra, mb, eqmap):
    # eqmap: recompColor -> set/val of mesen colours considered equal; if None, raw compare
    W,H = 256,240
    bands=15; bh=H//bands; bad=[0]*bands; tot=0
    for i,(a,b) in enumerate(zip(ra,mb)):
        if a==b: continue
        if eqmap is not None and eqmap.get(a)==b: continue
        y=i//W; tot+=1; bad[min(y//bh,bands-1)]+=1
    return 100.0*tot/(W*H), [100.0*bad[i]/(W*bh) for i in range(bands)]

def main():
    rd, md, od = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(od, exist_ok=True)
    R = frames(rd,"r*.png"); M = frames(md,"m*.png"); M.update(frames(md,"m*.bin"))
    common = sorted(set(R)&set(M))
    if not common:
        print("no matched frames (recomp %d, mesen %d)"%(len(R),len(M))); return 1
    imgs = {f:(list(load_png(R[f]).getdata()), list(load_m(M[f]).getdata())) for f in common}
    # learn global recomp->mesen colour map (most frequent mesen colour per recomp colour)
    votes = defaultdict(Counter)
    for f in common:
        ra,mb = imgs[f]
        for a,b in zip(ra,mb): votes[a][b]+=1
    eqmap = {a:c.most_common(1)[0][0] for a,c in votes.items()}
    npairs = sum(1 for a,b in eqmap.items() if a!=b)
    print("learned palette map: %d recomp colours, %d map to a different mesen RGB\n"%(len(eqmap),npairs))
    print("%-7s %9s %9s   worst norm band"%("frame","raw%","palNorm%"))
    rows=[]
    for f in common:
        ra,mb = imgs[f]
        raw,_ = band_diff(ra,mb,None)
        norm,bands = band_diff(ra,mb,eqmap)
        wi=max(range(len(bands)),key=lambda i:bands[i]); r0=wi*16; r1=r0+16
        flag="  <-- REAL diff" if norm>1.0 else ""
        print("%-7d %8.2f%% %8.2f%%   band %2d rows %3d-%3d=%4.1f%%%s"%(f,raw,norm,wi,r0,r1,bands[wi],flag))
        strip=Image.new("RGB",(256*2+8,240),(40,40,40))
        strip.paste(load_png(R[f]),(0,0)); strip.paste(load_m(M[f]),(264,0))
        rows.append((f,norm,strip))
    H=240+18
    sheet=Image.new("RGB",(256*2+8,H*len(rows)),(20,20,20)); dr=ImageDraw.Draw(sheet)
    for i,(f,norm,strip) in enumerate(rows):
        sheet.paste(strip,(0,i*H+18))
        dr.text((4,i*H+4),"frame %d  palNorm %.1f%%  (left=recomp right=Mesen)"%(f,norm),fill=(230,230,230))
    sp=os.path.join(od,"diff_sheet.png"); sheet.save(sp); print("\nwrote",sp)
    return 0

if __name__=="__main__":
    sys.exit(main())
