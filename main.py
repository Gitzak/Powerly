import sys
import subprocess
import winsound
import winreg
from pathlib import Path
from string import Template

from PySide6.QtCore import Qt, QPoint, QTimer, QSettings, QRectF, QStandardPaths
from PySide6.QtGui import QIcon, QFontDatabase, QFont, QPainter, QColor, QPixmap, QPolygon
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QSlider, QComboBox, QCheckBox, QSystemTrayIcon, QMenu, QFrame, QMessageBox, QSpinBox, QButtonGroup,
)
import battery
from language import translate as tr

NAME = "Powerly"
ASSETS = Path(__file__).resolve().parent / "assets"
RUN = r"Software\Microsoft\Windows\CurrentVersion\Run"
POSITIONS = ["En bas à droite", "En bas à gauche", "En haut à droite", "En haut à gauche"]
SOUNDS = ["Descente douce", "Chute feutrée", "Glissade", "Onde lente", "Courbe courte"]
# Accent and canvas, ordered as displayed in the palette.
THEMES = {
    "Lime": ("#c0ef5b", "#141910"),
    "Menthe": ("#60e6c2", "#10151e"),
    "Lagune": ("#50def5", "#0c1820"),
    "Bleu": ("#77b4ff", "#0e1629"),
    "Iris": ("#a49aff", "#17152a"),
    "Lavande": ("#d6a1ff", "#1b1426"),
    "Rose": ("#ff93c9", "#21131e"),
    "Corail": ("#ff8880", "#211517"),
    "Pêche": ("#ffa475", "#201712"),
    "Ambre": ("#ffca55", "#1d1911"),
}


def palette(name):
    accent, base = THEMES[name]

    def mix(left, right, weight):
        channels = zip(QColor(left).getRgb()[:3], QColor(right).getRgb()[:3])
        return QColor(*(round(a*(1-weight)+b*weight) for a,b in channels)).name()

    tint = mix(accent, "#d1dcf7", .62)
    return dict(accent=accent, base=base, panel=mix(base,tint,.10),
                control=mix(base,tint,.16), edge=mix(base,tint,.28),
                hover=mix(base,tint,.23), muted=mix(tint,"#aab4c5",.75),
                bright=mix(accent,"#ffffff",.25), ring=mix(base,accent,.44))


def power_icon(colors):
    image = QPixmap(128,128)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor(colors["accent"]))
    painter.drawRoundedRect(2,2,124,124,31,31)
    painter.setBrush(QColor(colors["base"]))
    painter.drawPolygon(QPolygon([QPoint(x,y) for x,y in
                                 [(74,13),(27,73),(58,73),(50,116),(101,52),(68,52)]]))
    painter.end()
    return QIcon(image)


STYLE = Template("""
QWidget {background:$base;color:#f3f6fc;font-family:Now;font-size:14px}
QLabel,QCheckBox,QSlider {background:transparent}
#heading {font-size:21px;font-weight:bold}
#small {font-size:13px;color:$muted}
#accent {color:$accent;font-weight:bold;font-size:18px}
#level {font-size:38px;font-weight:bold}
#card {background:$panel;border-radius:16px}
#toast {background:$panel;border:1px solid $ring;border-radius:15px}
QComboBox,QPushButton,QSpinBox {background:$control;border:1px solid $edge;border-radius:9px;padding:9px 13px}
QSpinBox:focus {border-color:$accent}
QComboBox:hover,QPushButton:hover {background:$hover}
QComboBox::drop-down {border:none;width:28px}
QComboBox::down-arrow {image:url(ARROW_PATH); width:12px;height:8px}
QComboBox QAbstractItemView,QMenu {background:$panel;selection-background-color:$hover;padding:6px}
QMenu::item {padding:8px 16px}
QMenu::item:selected {background:$hover}
#primary {background:$accent;color:#10141b;font-weight:bold;border:none;padding:13px}
#primary:hover {background:$bright}
QSlider::groove:horizontal {height:6px;border-radius:3px;background:$edge}
QSlider::sub-page:horizontal {background:$accent;border-radius:3px}
QSlider::handle:horizontal {background:#fafbff;border-radius:9px;width:18px;margin:-6px 0}
QCheckBox {spacing:10px}
QCheckBox::indicator {width:18px;height:18px;border-radius:5px;border:1px solid #526478}
QCheckBox::indicator:checked {background:$accent;border:4px solid $ring;width:12px;height:12px}
""".replace("ARROW_PATH", (ASSETS/"arrow.png").as_posix()))


def startup(enabled=None):
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, RUN, 0, winreg.KEY_READ | winreg.KEY_SET_VALUE) as key:
        if enabled is True:
            command = [sys.executable]
            if not getattr(sys, "frozen", False):
                command = [str(Path(sys.executable).with_name("pythonw.exe")), str(Path(__file__).resolve())]
            winreg.SetValueEx(key, NAME, 0, winreg.REG_SZ, subprocess.list2cmdline(command + ["--tray"]))
        elif enabled is False:
            try:
                winreg.DeleteValue(key, NAME)
            except FileNotFoundError:
                pass
        else:
            try:
                return bool(winreg.QueryValueEx(key, NAME)[0])
            except FileNotFoundError:
                return False


def label(text, style=""):
    obj = QLabel(text)
    obj.setObjectName(style)
    return obj


def row(layout, *items):
    line = QHBoxLayout()
    for item in items:
        if item is None:
            line.addStretch()
        else:
            line.addWidget(item)
    layout.addLayout(line)


class Gauge(QWidget):
    level = 0
    low = False

    def __init__(self):
        super().__init__()
        self.setFixedSize(120, 54)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(self.colors["ring"]))
        p.drawRoundedRect(111, 18, 6, 18, 3, 3)
        p.drawRoundedRect(0, 2, 108, 50, 10, 10)
        p.setBrush(QColor(self.colors["base"]))
        p.drawRoundedRect(2, 4, 104, 46, 9, 9)
        for i in range(10):
            p.setBrush(QColor(self.colors["edge"]))
            rect = QRectF(8+i*9.5, 10, 7, 34)
            p.drawRoundedRect(rect, 2, 2)
            p.save()
            p.setClipRect(QRectF(0, 0, 8+self.level*.95, 54))
            p.setBrush(QColor("#ffae69" if self.low else self.colors["accent"]))
            p.drawRoundedRect(rect, 2, 2)
            p.restore()


class Toast(QWidget):
    def __init__(self):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint |
                         Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_TranslucentBackground)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        frame = QFrame()
        frame.setObjectName("toast")
        outer.addWidget(frame)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(20, 17, 20, 19)
        self.logo = QLabel()
        self.title = label("", "accent")
        self.info = label("")
        row(layout, self.logo, label(NAME, "small"), None, self.title)
        layout.addWidget(self.info)
        self.setFixedWidth(388)

    def display(self, title, info, position):
        self.title.setText(title)
        self.info.setText(info)
        self.adjustSize()
        area = QApplication.primaryScreen().availableGeometry().adjusted(18, 18, -18, -18)
        self.move(area.left() if position % 2 else area.right()-self.width()+1,
                  area.top() if position >= 2 else area.bottom()-self.height()+1)
        self.show()


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(NAME)
        self.setFixedWidth(470)
        self.settings = QSettings(str(Path(QStandardPaths.writableLocation(
            QStandardPaths.AppLocalDataLocation)) / "settings.ini"), QSettings.IniFormat)
        # The original Descente douce moved from index 1 to index 0.
        if not self.settings.contains("soundSet"):
            if self.settings.value("sound", 0, int) == 1:
                self.settings.setValue("sound", 0)
            self.settings.setValue("soundSet", 2)
        self.toast = Toast()
        self.expiry = QTimer(self, singleShot=True)
        self.expiry.timeout.connect(self.toast.hide)
        self.ringing = False
        self.repeat_timer = QTimer(self)
        self.repeat_timer.setTimerType(Qt.PreciseTimer)
        self.repeat_timer.timeout.connect(self.repeat_alarm)
        self.last = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 24, 25, 23)
        layout.setSpacing(13)
        self.logo = QLabel()
        self.settings_button = QPushButton(tr("Paramètres"))
        self.settings_button.setCheckable(True)
        self.settings_button.setCursor(Qt.PointingHandCursor)
        self.settings_button.setAccessibleName(tr("Paramètres"))
        row(layout, self.logo, label(NAME, "heading"), None, self.settings_button)
        card = QFrame()
        card.setObjectName("card")
        layout.addWidget(card)
        inner = QHBoxLayout(card)
        inner.setContentsMargins(19, 17, 19, 17)
        details = QVBoxLayout()
        self.level = label("", "level")
        self.state = label("", "small")
        details.addWidget(self.level)
        details.addWidget(self.state)
        inner.addLayout(details)
        inner.addStretch()
        self.gauge = Gauge()
        inner.addWidget(self.gauge)
        self.panel = QWidget()
        layout.addWidget(self.panel)
        self.panel.hide()
        self.settings_button.toggled.connect(self.toggle_panel)
        layout = QVBoxLayout(self.panel)
        layout.setContentsMargins(0, 4, 0, 0)
        layout.setSpacing(13)
        self.threshold = QSlider(Qt.Horizontal)
        self.threshold.setRange(1, 100)
        self.threshold.setValue(self.settings.value("threshold", 25, int))
        self.value = label("", "accent")
        row(layout, label(tr("Seuil d'alerte")), None, self.value)
        layout.addWidget(self.threshold)
        layout.addWidget(label(tr("L'alarme se répète jusqu'au branchement du chargeur."), "small"))
        self.sound = QComboBox()
        self.position = QComboBox()
        for box, choices, key in [(self.sound, SOUNDS, "sound"), (self.position, POSITIONS, "position")]:
            box.addItems([tr(text) for text in choices])
            box.setCurrentIndex(max(0, min(len(choices)-1, self.settings.value(key, 0, int))))
            box.setMinimumWidth(188)
        hear = QPushButton(tr("Écouter"))
        hear.clicked.connect(self.listen)
        row(layout, label(tr("Sonnerie")), None, self.sound, hear)
        self.seconds = QSpinBox()
        self.seconds.setRange(1, 3600)
        self.seconds.setValue(self.settings.value("repeatSeconds", 3, int))
        self.seconds.setSuffix(" s")
        self.seconds.setAccessibleName(tr("Intervalle en secondes"))
        self.seconds.setAlignment(Qt.AlignCenter)
        self.seconds.setButtonSymbols(QSpinBox.NoButtons)
        self.seconds.setFixedWidth(96)
        minus, plus = QPushButton("-"), QPushButton("+")
        for button, step in [(minus, self.seconds.stepDown), (plus, self.seconds.stepUp)]:
            button.setFixedWidth(40)
            button.setAutoRepeat(True)
            button.clicked.connect(step)
        row(layout, label(tr("Répéter toutes les")), None, minus, self.seconds, plus)
        row(layout, label(tr("Position")), None, self.position)
        self.theme_buttons = QButtonGroup(self)
        self.theme_name = label("", "small")
        choices = QHBoxLayout()
        choices.setSpacing(2)
        choices.addWidget(label(tr("Thème")))
        choices.addSpacing(6)
        choices.addWidget(self.theme_name)
        choices.addStretch()
        for name, (color, _) in THEMES.items():
            button = QPushButton()
            button.setProperty("themeId", name)
            button.setToolTip(tr(name))
            button.setAccessibleName(tr(name))
            button.setCheckable(True)
            button.setCursor(Qt.PointingHandCursor)
            button.setFixedSize(27,27)
            button.setStyleSheet(f"""
                QPushButton {{padding:0;background:{color};border:none;
                              margin:3px;border-radius:10px;color:#10141b;
                              font-family:"Segoe UI Symbol";font-size:15px}}
                QPushButton:checked {{margin:1px;border-radius:12px}}
                QPushButton:hover,QPushButton:focus {{border:1px solid white}}
            """)
            self.theme_buttons.addButton(button)
            choices.addWidget(button)
        layout.addLayout(choices)
        self.theme_buttons.buttonClicked.connect(lambda button: self.apply_theme(button.property("themeId")))
        self.auto = QCheckBox(tr("Démarrer avec Windows"))
        self.auto.setChecked(startup())
        self.auto.clicked.connect(self.toggle_start)
        layout.addWidget(self.auto)
        test = QPushButton(tr("Tester la notification"))
        test.setObjectName("primary")
        test.clicked.connect(self.preview)
        layout.addWidget(test)
        layout.addWidget(label(tr("Réglages enregistrés. Fermer garde l'appli active."), "small"))
        self.tray = QSystemTrayIcon(self.windowIcon(), self)
        self.menu = QMenu(self)
        self.summary = self.menu.addAction("")
        self.summary.setEnabled(False)
        self.menu.addAction(tr("Paramètres"), self.open_settings)
        self.menu.addAction(tr("Tester la notification"), self.preview)
        self.menu.addSeparator()
        self.menu.addAction(tr("Quitter"), QApplication.quit)
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(self.activate)
        self.apply_theme(self.settings.value("theme", "Menthe"))
        self.tray.show()
        self.threshold.valueChanged.connect(self.configure)
        self.position.currentIndexChanged.connect(self.configure)
        self.sound.currentIndexChanged.connect(self.configure)
        self.seconds.valueChanged.connect(self.configure)
        self.configure()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(1000)
        self.toggle_panel(False)

    def toggle_panel(self, expanded):
        self.panel.setVisible(expanded)
        self.settings_button.setText(tr("Paramètres") + ("   ×" if expanded else ""))
        self.settings_button.setToolTip(tr("Réduire les paramètres") if expanded else tr("Afficher les paramètres"))
        self.layout().activate()
        self.setFixedHeight(self.layout().sizeHint().height())
        if expanded and self.isVisible():
            area = self.screen().availableGeometry()
            frame = self.frameGeometry()
            if frame.bottom() > area.bottom():
                self.move(frame.left(), max(area.top(), area.bottom() - frame.height() + 1))

    def open_settings(self):
        self.open_window()
        self.settings_button.setChecked(True)

    def apply_theme(self, name):
        if name not in THEMES:
            name = "Menthe"
        colors = palette(name)
        self.gauge.colors = colors
        self.gauge.update()
        self.theme_name.setText(tr(name))
        for button in self.theme_buttons.buttons():
            selected = button.property("themeId") == name
            button.setChecked(selected)
            button.setText("✓" if selected else "")
        QApplication.instance().setStyleSheet(STYLE.substitute(colors))
        icon = power_icon(colors)
        self.setWindowIcon(icon)
        self.tray.setIcon(icon)
        self.logo.setPixmap(icon.pixmap(32,32))
        self.toast.logo.setPixmap(icon.pixmap(24,24))
        self.settings.setValue("theme", name)
        self.settings.sync()

    def toggle_start(self, checked):
        try:
            startup(checked)
        except OSError as error:
            self.auto.setChecked(not checked)
            QMessageBox.warning(self, NAME, str(error))

    def configure(self):
        self.value.setText(f"{self.threshold.value()}%")
        for key, val in [("threshold", self.threshold.value()), ("sound", self.sound.currentIndex()),
                         ("position", self.position.currentIndex()), ("repeatSeconds", self.seconds.value())]:
            self.settings.setValue(key, val)
        self.settings.sync()
        interval = self.seconds.value() * 1000
        if interval != self.repeat_timer.interval():
            self.repeat_timer.setInterval(interval)
        self.refresh(force=True)

    def open_window(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def activate(self, reason):
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self.open_window()

    def closeEvent(self, event):
        self.hide()
        self.settings_button.setChecked(False)
        event.ignore()

    def repeat_alarm(self):
        self.refresh()
        if self.ringing:
            self.listen()

    def listen(self):
        flags = winsound.SND_FILENAME | winsound.SND_ASYNC
        try:
            winsound.PlaySound(str(ASSETS / f"{self.sound.currentIndex()}.wav"), flags)
        except RuntimeError:
            QApplication.beep()

    def preview(self):
        if not self.ringing:
            self.toast.display(f"Test - {self.threshold.value()}%", tr("Batterie faible. Branchez le chargeur."),
                               self.position.currentIndex())
            self.expiry.start(4500)
        self.listen()

    def refresh(self, force=False):
        current = battery.read()
        if current == self.last and not force:
            return
        self.last = current
        low = current.low(self.threshold.value())
        self.level.setText(current.label())
        self.state.setText(current.status())
        self.gauge.level, self.gauge.low = current.level or 0, low
        self.gauge.update()
        summary = f"{current.label()} - {current.status()}"
        self.tray.setToolTip(NAME + "\n" + summary)
        self.summary.setText(summary)
        pos = self.position.currentIndex()
        if low:
            self.expiry.stop()
            self.toast.display(current.label(), tr("Batterie faible. Branchez le chargeur."), pos)
            if not self.ringing:
                self.listen()
                self.repeat_timer.start()
        elif self.ringing:
            self.repeat_timer.stop()
            winsound.PlaySound(None, 0)
            self.toast.hide()
            if current.online:
                self.toast.display(current.label(), current.status(), pos)
                self.expiry.start(3500)
        self.ringing = low


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(NAME)
    app.setQuitOnLastWindowClosed(False)
    sock = QLocalSocket()
    sock.connectToServer(NAME)
    if sock.waitForConnected(500):
        sock.write(b"quit" if "--quit" in sys.argv else b"show")
        sock.waitForBytesWritten(500)
        return
    if "--quit" in sys.argv:
        return
    server = QLocalServer()
    server.setSocketOptions(QLocalServer.UserAccessOption)
    if not server.listen(NAME):
        return
    for font in ASSETS.glob("*.otf"):
        QFontDatabase.addApplicationFont(str(font))
    app.setFont(QFont("Now", 10))
    app.setWindowIcon(QIcon(str(ASSETS / "power.ico")))
    window = Window()

    def handle():
        peer = server.nextPendingConnection()
        if peer.bytesAvailable() or peer.waitForReadyRead(500):
            if peer.readAll().data() == b"quit":
                app.quit()
            else:
                window.open_window()
        peer.deleteLater()

    server.newConnection.connect(handle)
    if "--tray" not in sys.argv:
        window.open_window()
    app.exec()
    window.tray.hide()
    winsound.PlaySound(None, 0)


if __name__ == "__main__":
    main()

