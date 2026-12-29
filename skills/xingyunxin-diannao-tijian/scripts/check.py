#!/usr/bin/env python3
"""只读电脑体检：磁盘/内存/CPU/大文件/临时文件/启动项(Windows)。不改任何东西。"""
import os, shutil, sys, tempfile, time, platform, json

def gb(n): return round(n/1024**3,2)

def main():
    r={"系统":platform.platform()}
    home=os.path.expanduser("~")
    for label,path in [("系统盘",os.path.splitdrive(home)[0]+"\\" if os.name=="nt" else "/"),("用户目录",home)]:
        try:
            u=shutil.disk_usage(path)
            r[label]={"总GB":gb(u.total),"已用GB":gb(u.used),"剩余GB":gb(u.free),"已用%":round(u.used/u.total*100,1)}
        except Exception as e: r[label]=f"查不到:{e}"
    try:
        r["CPU核数"]=os.cpu_count()
        if hasattr(os,"getloadavg"): r["负载1分钟"]=round(os.getloadavg()[0],2)
    except Exception: pass
    # 临时文件
    tmp=tempfile.gettempdir(); old=0; oldn=0; cutoff=time.time()-30*86400
    for root,dirs,files in os.walk(tmp):
        dirs[:]=dirs[:50]
        for f in files[:2000]:
            p=os.path.join(root,f)
            try:
                st=os.stat(p)
                if st.st_mtime<cutoff: old+=st.st_size; oldn+=1
            except OSError: pass
    r["30天以上临时文件"]={"数量":oldn,"大小MB":round(old/1024**2,1),"目录":tmp}
    # 大文件 top10（用户目录，限深度）
    big=[]
    for root,dirs,files in os.walk(home):
        depth=root[len(home):].count(os.sep)
        if depth>3: dirs[:]=[]; continue
        dirs[:]=[d for d in dirs if not d.startswith(".")][:30]
        for f in files:
            p=os.path.join(root,f)
            try:
                s=os.path.getsize(p)
                if s>200*1024**2: big.append((s,p))
            except OSError: pass
    big.sort(reverse=True)
    r["大文件Top10"]=[{"MB":round(s/1024**2),"路径":p} for s,p in big[:10]]
    if os.name=="nt":
        try:
            import winreg
            items=[]
            for hive,path in [(winreg.HKEY_CURRENT_USER,r"Software\Microsoft\Windows\CurrentVersion\Run"),
                              (winreg.HKEY_LOCAL_MACHINE,r"Software\Microsoft\Windows\CurrentVersion\Run")]:
                try:
                    k=winreg.OpenKey(hive,path); i=0
                    while True:
                        try: items.append(winreg.EnumValue(k,i)[0]); i+=1
                        except OSError: break
                except OSError: pass
            r["开机启动项(只读)"]=items
        except Exception as e: r["开机启动项"]=f"查不到:{e}"
    print(json.dumps(r,ensure_ascii=False,indent=2))

if __name__=="__main__": main()
