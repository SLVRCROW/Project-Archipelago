"""Project Archipelago • standalone Qt observatory or embeddable Cathedral view."""
import math
import random
from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QLinearGradient
from PySide6.QtWidgets import QApplication, QWidget
from landscape import SITES, frontier, load

K = Qt.Key
GOLD, ICE, DIM = "#ffcb78", "#86f6ef", "#adc3dc"


class Observatory(QWidget):
    def __init__(self, points, parent=None):
        super().__init__(parent)
        self.points = points
        self.setWindowTitle("Project Archipelago   /   Nuclear landscape")
        self.setMinimumSize(900, 580)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.site = 0
        self.selected = SITES[0]
        self.estimates = False
        self.flat = False
        self.angle, self.tilt, self.zoom = -.32, .84, 1.
        self.drag = None
        self.hits = []
        rng = random.Random(184)
        self.sky = [(rng.random(), rng.random(), rng.randrange(35, 180)) for _ in range(900)]

    def keyPressEvent(self, event):
        k = event.key()
        if k == K.Key_Escape:
            self.close()
        elif k == K.Key_F11:
            self.showNormal() if self.isFullScreen() else self.showFullScreen()
        elif k == K.Key_Space:
            self.flat = not self.flat
        elif k == K.Key_E:
            self.estimates = not self.estimates
            if not self.estimates and self.selected in self.points:
                if self.points[self.selected].category == "estimate":
                    self.selected = SITES[self.site]
        elif k == K.Key_Home:
            self.angle, self.tilt, self.zoom = -.32, .84, 1.
        elif k in (K.Key_1, K.Key_2, K.Key_3):
            self.site = k - int(K.Key_1)
            self.selected = SITES[self.site]
        else:
            return super().keyPressEvent(event)
        self.update()

    def wheelEvent(self, event):
        self.zoom = min(2.3, max(.65, self.zoom * 1.12**(event.angleDelta().y()/120)))
        self.update()

    def mousePressEvent(self, event):
        self.drag = event.position()
        self.rotated = False

    def mouseMoveEvent(self, event):
        if self.drag is None or self.flat:
            return
        delta = event.position() - self.drag
        if self.rotated or delta.manhattanLength() > 4:
            self.rotated = True
            self.drag = event.position()
            self.angle += delta.x()*.007
            self.tilt = min(1.5, max(.16, self.tilt+delta.y()*.006))
            self.update()

    def mouseReleaseEvent(self, event):
        if self.drag is not None and not self.rotated and self.hits:
            dist, key = min(((event.position()-p).manhattanLength(), key)
                            for p, key in self.hits)
            if dist < 19:
                self.selected = key
                if key in SITES:
                    self.site = SITES.index(key)
        self.drag = None
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        panel = w - 297
        bg = QLinearGradient(0, 0, w, h)
        for t, col in [(0,"#050913"), (.52,"#10253a"), (1,"#1f132b")]:
            bg.setColorAt(t, QColor(col))
        p.fillRect(self.rect(), bg)
        for x, y, alpha in self.sky:
            p.setPen(QColor(190, 225, 255, alpha))
            p.drawPoint(QPointF(x*w, y*h))

        def text(x, y, message, size=14, color=DIM, face="Consolas"):
            font = QFont(face)
            font.setPixelSize(size)
            p.setFont(font)
            p.setPen(QColor(color))
            p.drawText(QPointF(x,y), message)

        text(30, 33, "T H E   I N F I N I T E   C A T H E D R A L     /     0 1", 13, GOLD)
        text(30, 76, "Project Archipelago", 36, "#fff1db", "Georgia")
        text(30, 102, "NUBASE2020   /   Ground states   /   "+("Flat chart" if self.flat else "Height = log₁₀(T / 1 µs)"))
        p.save()
        p.setClipRect(QRectF(0,110,panel,h-178))
        scale = min((panel-75)/55, (h-230)/36)*self.zoom
        a = 0 if self.flat else self.angle
        tilt = math.pi/2 if self.flat else self.tilt

        def project(z,n,height=0):
            x,y = n-166,114-z
            return QPointF(panel*.5+scale*(x*math.cos(a)-y*math.sin(a)),
                           h*.5+30+scale*((y*math.cos(a)+x*math.sin(a))*math.sin(tilt)
                                         -height*math.cos(tilt)))

        for n in range(142,191,2):
            p.setPen(QPen(QColor("#ae8750" if n==184 else "#29445a"),1))
            p.drawLine(project(100,n),project(128,n))
            if n in (142,154,166,178,184,190):
                q = project(100,n)
                text(q.x()-10,q.y()+18,str(n),12,GOLD if n==184 else DIM)
        for z in range(100,129,2):
            p.setPen(QColor("#29445a"))
            p.drawLine(project(z,142),project(z,190))
            if z%4==0:
                q = project(z,142)
                text(q.x()-27,q.y()+3,str(z),12)
        self.hits = []
        for key, point in self.points.items():
            est = point.category=="estimate"
            if est and not self.estimates:
                continue
            value = math.log10(point.seconds)
            q = project(*key, value+6)
            base = project(*key)
            hue = QColor.fromHsvF(.55-.46*min(1,max(0,(value+6)/12)),.65,1)
            if est:
                hue = QColor("#bd92ee")
            p.setPen(QPen(QColor(hue.red(),hue.green(),hue.blue(),105),1))
            p.drawLine(base,q)
            p.setPen(hue)
            p.setBrush(Qt.BrushStyle.NoBrush if est else hue)
            r = max(2,min(5,scale*.27))
            p.drawEllipse(q,r,r)
            if key==self.selected:
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.setPen(QPen(QColor("white"),2))
                p.drawEllipse(q,9,9)
            self.hits.append((q,key))
        for i,key in enumerate(SITES):
            q = project(*key)
            p.setBrush(QColor("#191c2e"))
            p.setPen(QPen(QColor(GOLD),2 if self.selected==key else 1))
            p.drawEllipse(q,11,11)
            text(q.x()-4,q.y()+5,str(i+1),14,GOLD)
            self.hits.append((q,key))
        p.restore()
        p.fillRect(QRectF(panel,0,297,h),QColor(5,10,23,222))
        x = panel+20
        text(x,35,"SHELL HYPOTHESES",16,GOLD)
        for i,(z,n) in enumerate(SITES):
            text(x,70+27*i,f"{i+1}    Z {z}   N {n}   A {z+n}",15,ICE if i==self.site else DIM)
        text(x,155,"Bender et al. · 1999",13)
        text(x,176,"Markers carry no lifetime.",13)
        z,n = self.selected
        pt = self.points.get(self.selected)
        text(x,222,pt.name if pt else "Unmeasured here",24,"#fff1db","Georgia")
        text(x,252,f"Z {z}  /  N {n}  /  A {z+n}",15,ICE)
        if pt:
            lines = [pt.category.upper(), "Half-life   "+pt.raw,
                     "dT (same unit)   "+(pt.uncertainty or "—"), f"Source row   {pt.line}"]
        else:
            last = frontier(self.points,z)
            lines = (["Last evaluated N   "+str(last),f"Gap   {n-last} neutrons"] if last else
                     ["No evaluated half-lives", "in this element's row."])
            lines += ["","No extrapolation applied."]
        for i,line in enumerate(lines):
            text(x,289+i*24,line,14)
        text(x,h-141,"N   neutrons   /   Z   protons",13)
        text(x,h-110,"●  shorter       →     longer",14)
        for j in range(140):
            p.fillRect(x+j,h-98,1,5,QColor.fromHsvF(.55-.46*j/140,.65,1))
        text(x,h-73,"µs       s       ~12 days",12)
        text(x,h-35,"○  # estimates  "+("ON" if self.estimates else "OFF"),14,"#d1a6ff")
        text(25,h-45,"Drag  rotate   ·   Wheel  zoom   ·   Click  inspect   ·   1–3  sites",13)
        text(25,h-20,"Space  flat / 3D    E  estimates    Home  reset    F11  full    Esc  exit",13)
        p.end()


if __name__ == "__main__":
    app = QApplication([])
    view = Observatory(load())
    view.showMaximized()
    app.exec()
