import math
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

YEAR_SECONDS = 365.25 * 24 * 60 * 60

def cdf(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
def pdf(x): return math.exp(-x*x/2) / math.sqrt(2*math.pi)

def bs(S,K,T,r,s,typ):
    d1=(math.log(S/K)+(r+s*s/2)*T)/(s*math.sqrt(T)); d2=d1-s*math.sqrt(T)
    if typ=="Call":
        price=S*cdf(d1)-K*math.exp(-r*T)*cdf(d2); delta=cdf(d1)
        theta=(-S*pdf(d1)*s/(2*math.sqrt(T))-r*K*math.exp(-r*T)*cdf(d2))/365
        rho=K*T*math.exp(-r*T)*cdf(d2)/100
    else:
        price=K*math.exp(-r*T)*cdf(-d2)-S*cdf(-d1); delta=cdf(d1)-1
        theta=(-S*pdf(d1)*s/(2*math.sqrt(T))+r*K*math.exp(-r*T)*cdf(-d2))/365
        rho=-K*T*math.exp(-r*T)*cdf(-d2)/100
    gamma=pdf(d1)/(S*s*math.sqrt(T)); vega=S*pdf(d1)*math.sqrt(T)/100
    return price,delta,gamma,vega,theta,rho

def parse_datetime(text):
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try: return datetime.strptime(text.strip(),fmt)
        except ValueError: pass
    raise ValueError("Дата должна быть в формате YYYY-MM-DD HH:MM")

def run():
    try:
        S=float(e["S"].get()); K=float(e["K"].get()); r=float(e["r"].get())/100; s=float(e["s"].get())/100; typ=kind.get()
        calc_dt=parse_datetime(e["calc_dt"].get()); expiry_dt=parse_datetime(e["expiry_dt"].get())
        seconds=(expiry_dt-calc_dt).total_seconds(); T=seconds/YEAR_SECONDS
        if min(S,K,s)<=0: raise ValueError("S, K и σ должны быть > 0")
        if seconds<=0: raise ValueError("Дата экспирации должна быть позже даты расчёта")
        out=bs(S,K,T,r,s,typ)
        for var,val in zip(vars_[1:],out): var.set(f"{val:.6f}")
        vars_[0].set(f"{T:.8f} лет ({seconds/86400:.4f} дней)")
        prices=[max(.01,.5*K)+K*i/100 for i in range(101)]; sigmas=[max(.001,s*.4+s*1.2*i/100) for i in range(101)]
        d=[bs(x,K,T,r,s,typ)[1] for x in prices]; v=[bs(S,K,T,r,x,typ)[3] for x in sigmas]
        ax1.clear(); ax1.plot(prices,d); ax1.set_title("Delta vs цена актива"); ax1.set_xlabel("S"); ax1.set_ylabel("Delta"); ax1.grid(alpha=.25)
        ax2.clear(); ax2.plot([x*100 for x in sigmas],v); ax2.set_title("Vega vs волатильность"); ax2.set_xlabel("σ (%)"); ax2.set_ylabel("Vega / 1 п.п."); ax2.grid(alpha=.25)
        fig.tight_layout(); canvas.draw()
    except Exception as ex: messagebox.showerror("Ошибка",str(ex))

root=tk.Tk(); root.title("Black-Scholes Greeks"); root.geometry("1100x800")
style=ttk.Style(); style.configure("Title.TLabel",font=("Arial",20,"bold")); style.configure("R.TLabel",font=("Arial",12,"bold"))
ttk.Label(root,text="Black-Scholes Greeks",style="Title.TLabel").pack(pady=10)
ttk.Label(root,text="Дата расчёта → дата экспирации • Цена • Delta • Gamma • Vega • Theta • Rho").pack()
top=ttk.Frame(root); top.pack(fill="x",padx=25,pady=12)
p=ttk.LabelFrame(top,text="Параметры",padding=12); p.pack(side="left")
labels=[("S","Цена актива"),("K","Strike"),("r","Ставка (%)"),("s","Волатильность σ (%)"),("calc_dt","Дата-время расчёта"),("expiry_dt","Дата-время экспирации")]
now=datetime.now().replace(second=0,microsecond=0); defaults=["100","100","5","20",now.strftime("%Y-%m-%d %H:%M"),(now.replace(hour=23,minute=59)).strftime("%Y-%m-%d %H:%M")]
e={}
for i,(k,l) in enumerate(labels):
    ttk.Label(p,text=l).grid(row=i,column=0,sticky="w",pady=4); x=ttk.Entry(p,width=24); x.insert(0,defaults[i]); x.grid(row=i,column=1,pady=4); e[k]=x
ttk.Label(p,text="Тип").grid(row=6,column=0,sticky="w",pady=4); kind=tk.StringVar(value="Call"); ttk.Combobox(p,textvariable=kind,values=["Call","Put"],state="readonly",width=21).grid(row=6,column=1); ttk.Button(p,text="РАССЧИТАТЬ",command=run).grid(row=7,columnspan=2,pady=10)
rbox=ttk.LabelFrame(top,text="Результаты",padding=12); rbox.pack(side="left",padx=25)
names=["Время до экспирации","Цена опциона","Delta","Gamma","Vega","Theta / день","Rho"]; vars_=[tk.StringVar(value="—") for _ in names]
for i,(n,v) in enumerate(zip(names,vars_)): ttk.Label(rbox,text=n).grid(row=i,column=0,sticky="w",pady=4); ttk.Label(rbox,textvariable=v,style="R.TLabel").grid(row=i,column=1,padx=18)
plot=ttk.LabelFrame(root,text="Графики",padding=5); plot.pack(fill="both",expand=True,padx=25,pady=10)
fig=Figure(figsize=(10,4.5),dpi=100); ax1=fig.add_subplot(121); ax2=fig.add_subplot(122); canvas=FigureCanvasTkAgg(fig,master=plot); canvas.get_tk_widget().pack(fill="both",expand=True)
run(); root.mainloop()
