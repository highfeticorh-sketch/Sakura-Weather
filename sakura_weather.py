"""Sakura Weather — Windows desktop app built with Tkinter."""
from dpi import enable_native_dpi, get_scale, BASE_W, BASE_H

# This call must precede all Tk window creation.
if __name__ == "__main__":
    enable_native_dpi()

import tkinter as tk
import threading
import queue
from weather_icons import make_icon, SIDE
from weather import CITIES, condition, get_weather

BG = "#100d1c"
CARD = "#1c172c"
LINE = "#352942"
PINK = "#f4a8cf"
WHITE = "#f8f4ff"
MUTED = "#b9afcc"
FONT = "Microsoft YaHei UI"
NUMBER = "Segoe UI"


class NativeCanvas(tk.Canvas):
    """Keep the layout in logical units but draw directly at device resolution."""
    def __init__(self, root, scale):
        self.factor = scale
        super().__init__(root, width=round(BASE_W*scale),
                         height=round(BASE_H*scale), bg=BG, highlightthickness=0)

    def _coords(self, coords):
        if len(coords)==1 and isinstance(coords[0], (list, tuple)):
            coords=coords[0]
        return tuple(v*self.factor for v in coords)

    def _width(self, kw):
        if "width" in kw:
            kw["width"]=max(1,kw["width"]*self.factor)
        return kw

    def create_line(self,*coords,**kw):
        return super().create_line(*self._coords(coords),**self._width(kw))

    def create_polygon(self,*coords,**kw):
        return super().create_polygon(*self._coords(coords),**self._width(kw))

    def create_oval(self,*coords,**kw):
        return super().create_oval(*self._coords(coords),**self._width(kw))

    def create_text(self,*coords,**kw):
        family,size,*style=kw["font"]
        # Negative font size in Tk means physical pixels, not points.
        kw["font"]=(family,-max(1,round(size*4/3*self.factor)),*style)
        return super().create_text(*self._coords(coords),**kw)

    def create_image(self,*coords,**kw):
        return super().create_image(*self._coords(coords),**kw)

class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.city = "东京"
        self.cache = {}
        self.results = queue.Queue()
        self.request_id = 0
        self.loading = False
        self.pinned = False
        self.images = {}
        self.scale = get_scale(root)
        self.status = "正在连接天气服务…"
        root.title("Sakura Weather")
        root.configure(bg=BG)
        root.resizable(False, False)
        self.canvas = NativeCanvas(root, self.scale)
        self.canvas.pack()
        self.draw()
        self.refresh()
        root.after(100, self.poll)
        root.after(600_000, self.auto_refresh)

    def text(self, x, y, text, size=12, color=WHITE, anchor="w", bold=False, font=FONT):
        self.canvas.create_text(x, y, text=text, fill=color, anchor=anchor,
                                font=(font, size, "bold" if bold else "normal"))

    def rounded(self, x1, y1, x2, y2, r, fill, outline=""):
        points = [x1+r,y1,x2-r,y1,x2,y1,x2,y1+r,x2,y2-r,x2,y2,
                  x2-r,y2,x1+r,y2,x1,y2,x1,y2-r,x1,y1+r,x1,y1]
        return self.canvas.create_polygon(points, smooth=True, splinesteps=40,
                                          fill=fill, outline=outline, width=1)

    def button(self, x, y, w, h, title, action, active=False):
        c = self.canvas
        tag = "button_" + str(x) + "_" + str(y)
        shape = self.rounded(x, y, x+w, y+h, 15,
                             "#53334d" if active else "#231c35",
                             PINK if active else LINE)
        label = c.create_text(x+w/2, y+h/2, text=title, fill=PINK if active else WHITE,
                              font=(FONT, 10, "bold" if active else "normal"))
        for item in (shape, label):
            c.addtag_withtag(tag, item)
        c.tag_bind(tag, "<Button-1>", lambda _event: action())
        c.tag_bind(tag, "<Enter>", lambda _event: c.configure(cursor="hand2"))
        c.tag_bind(tag, "<Leave>", lambda _event: c.configure(cursor=""))

    def icon(self, x, y, kind, s=1):
        pixels=round(SIDE*s*self.scale)
        key=(kind,pixels)
        if key not in self.images:
            self.images[key]=tk.PhotoImage(master=self.root,
                                           data=make_icon(kind,pixels), format="png")
        self.canvas.create_image(x,y,image=self.images[key])

    def draw(self):
        c = self.canvas
        c.delete("all")
        # An original dark plum gradient, layered with subtle blossom-like lights.
        for y in range(660):
            t = y / 660
            color = f"#{int(27-11*t):02x}{int(18-5*t):02x}{int(44-16*t):02x}"
            c.create_line(0,y,520,y,fill=color,width=1.2)
        self.text(26,31,"✿",22,PINK,font=NUMBER)
        self.text(62,29,"SAKURA WEATHER",15,PINK,bold=True,font=NUMBER)
        self.text(62,50,"桜の天気 · 天气与你",10,MUTED)
        self.button(392,20,102,29,"取消置顶" if self.pinned else "窗口置顶",self.toggle_pin,self.pinned)
        for i, name in enumerate(CITIES):
            self.button(26+i*158,76,152,36,name,lambda city=name:self.select(city),name==self.city)

        self.rounded(26,128,494,305,24,CARD,LINE)
        # Soft petal accents in the spare upper-right area.
        for x,y,r in ((420,151,4),(455,169,3),(376,144,2),(467,209,2)):
            c.create_oval(x-r,y-r,x+r,y+r,fill="#895779",outline="")
        data = self.cache.get(self.city)
        self.text(48,153,CITIES[self.city][0],20,WHITE,bold=True,font=NUMBER)
        if data:
            current, kind = condition(data["code"], data["day"])
            self.text(44,220,f"{data['temperature']:.0f}°",52,WHITE,font=NUMBER)
            self.text(50,278,f"{current}  ·  体感 {data['feels_like']:.0f}°C",12,PINK)
            self.icon(397,220,kind,1.25)
        else:
            self.text(48,220,"—°",52,WHITE,font=NUMBER)
            self.text(50,278,"等待天气数据",12,MUTED)

        self.rounded(26,320,254,385,16,CARD,LINE)
        self.rounded(266,320,494,385,16,CARD,LINE)
        self.text(43,338,"湿度",10,MUTED)
        self.text(43,364,f"{data['humidity']:.0f}%" if data else "—",20,WHITE,font=NUMBER)
        self.text(283,338,"风速",10,MUTED)
        self.text(283,364,f"{data['wind']:.1f} km/h" if data else "—",20,WHITE,font=NUMBER)

        self.text(28,408,"未来 6 小时",12,PINK,bold=True)
        self.rounded(26,425,494,504,16,CARD,LINE)
        hourly = data["hourly"] if data else []
        for i in range(6):
            x=65+i*78
            if i < len(hourly):
                t,temp,code,day=hourly[i]
                self.text(x,440,t[11:16],9,MUTED,"center",font=NUMBER)
                self.icon(x,464,condition(code,bool(day))[1],0.38)
                self.text(x,490,f"{temp:.0f}°" if temp is not None else "—",11,WHITE,"center",font=NUMBER)
            else:
                self.text(x,465,"—",12,MUTED,"center")
        self.text(28,525,"未来 3 天",12,PINK,bold=True)
        self.rounded(26,542,494,603,16,CARD,LINE)
        days = data["days"] if data else []
        for i in range(3):
            x=104+i*156
            if i<len(days):
                date,hi,lo,code=days[i]
                self.text(x,557,"今天" if i==0 else date[5:].replace("-","/"),10,MUTED,"center")
                self.text(x,581,f"{lo:.0f}° / {hi:.0f}°" if hi is not None and lo is not None else "—",12,WHITE,"center",font=NUMBER)
            else:
                self.text(x,576,"—",12,MUTED,"center")
        self.text(28,620,self.status,9,PINK if self.loading else MUTED)
        self.text(28,641,"Open-Meteo · 日本当地时间",9,MUTED)
        self.button(412,612,82,34,"刷新",self.refresh)

    def toggle_pin(self):
        self.pinned = not self.pinned
        self.root.attributes("-topmost", self.pinned)
        self.draw()

    def select(self, city):
        if city != self.city:
            self.city = city
            self.refresh()

    def refresh(self):
        self.request_id += 1
        rid, city = self.request_id, self.city
        self.loading = True
        self.status = "正在查询…（旧数据仍可显示）" if city in self.cache else "正在查询天气…"
        self.draw()
        def worker():
            try:
                self.results.put((rid,city,get_weather(city),None))
            except Exception as exc:
                self.results.put((rid,city,None,str(exc)))
        threading.Thread(target=worker,daemon=True).start()

    def poll(self):
        while True:
            try:
                rid,city,data,error = self.results.get_nowait()
            except queue.Empty:
                break
            if rid != self.request_id or city != self.city:
                continue
            self.loading = False
            if error:
                self.status = "连接失败 · 显示上次数据" if city in self.cache else "连接失败 · 检查网络后刷新"
            else:
                self.cache[city] = data
                self.status = "数据时间 " + data["time"].replace("T"," ")
            self.draw()
        self.root.after(100,self.poll)

    def auto_refresh(self):
        if not self.loading:
            self.refresh()
        self.root.after(600_000,self.auto_refresh)

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    root.update_idletasks()
    app = WeatherApp(root)
    root.update_idletasks()
    width, height = round(BASE_W*app.scale), round(BASE_H*app.scale)
    x = max(0, (root.winfo_screenwidth()-width)//2)
    root.geometry(f"{width}x{height}+{x}+20")
    root.deiconify()
    root.mainloop()
