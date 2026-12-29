#!/usr/bin/env python3
"""隔离式清理：preview只列清单，apply移入隔离区写日志，undo按日志恢复。绝不真删。"""
import os, sys, tempfile, time, shutil, json, argparse

Q=os.path.join(os.path.expanduser("~"),".xingyunxin-tijian-quarantine")
LOG=os.path.join(Q,"restore-log.json")

def candidates(days):
    tmp=tempfile.gettempdir(); cutoff=time.time()-days*86400; out=[]
    for root,dirs,files in os.walk(tmp):
        dirs[:]=dirs[:50]
        for f in files:
            p=os.path.join(root,f)
            try:
                st=os.stat(p)
                if st.st_mtime<cutoff: out.append((p,st.st_size))
            except OSError: pass
    return out

def preview(days):
    c=candidates(days)
    print(f"拟隔离 {len(c)} 个 {days}天以上临时文件，共 {round(sum(s for _,s in c)/1024**2,1)} MB（移入隔离区，不删除，可撤销）")
    for p,s in c[:50]: print(f"  {round(s/1024)}KB  {p}")
    if len(c)>50: print(f"  …等共{len(c)}个")
    return c

def apply(days):
    c=preview(days); os.makedirs(Q,exist_ok=True)
    log=json.load(open(LOG)) if os.path.exists(LOG) else []
    moved=0
    for p,s in c:
        dest=os.path.join(Q,f"{int(time.time())}_{moved}_{os.path.basename(p)}")
        try: shutil.move(p,dest); log.append({"from":p,"to":dest}); moved+=1
        except OSError as e: print("跳过",p,e)
    json.dump(log,open(LOG,"w"),ensure_ascii=False,indent=2)
    print(f"已隔离 {moved} 个，日志 {LOG}，撤销运行: python fix.py undo")

def undo():
    if not os.path.exists(LOG): print("无恢复日志"); return
    log=json.load(open(LOG)); ok=0
    for e in reversed(log):
        try:
            os.makedirs(os.path.dirname(e["from"]),exist_ok=True)
            shutil.move(e["to"],e["from"]); ok+=1
        except OSError as ex: print("恢复失败",e["from"],ex)
    os.remove(LOG); print(f"已恢复 {ok} 个文件")

if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("cmd",choices=["preview","apply","undo"])
    ap.add_argument("--days",type=int,default=30); a=ap.parse_args()
    {"preview":lambda:preview(a.days),"apply":lambda:apply(a.days),"undo":undo}[a.cmd]()
