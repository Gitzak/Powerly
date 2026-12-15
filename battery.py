import ctypes as ct
from dataclasses import dataclass

from language import translate as tr


class PowerStatus(ct.Structure):
    _fields_ = [(key, ct.c_ubyte) for key in ("ac", "flags", "percent", "saving")] + [
        ("remaining", ct.c_uint32), ("full", ct.c_uint32)]


@dataclass(frozen=True)
class Battery:
    level: int | None
    online: bool | None
    charging: bool = False
    minutes: int | None = None

    def low(self, threshold):
        return self.online is False and self.level is not None and self.level <= threshold

    def status(self):
        if self.level is None:
            return tr("Niveau indisponible")
        if self.online is None:
            return tr("Alimentation inconnue")
        if self.online:
            if self.level == 100:
                return tr("Branché - Charge complète")
            return tr("Branché - En charge") if self.charging else tr("Branché - Charge en pause")
        if self.minutes is None:
            return tr("Sur batterie")
        h, m = divmod(self.minutes, 60)
        return tr("Sur batterie - Environ ") + (f"{h} h " if h else "") + f"{m} min"

    def label(self):
        return "--" if self.level is None else f"{self.level}%"


def read():
    s = PowerStatus()
    if not ct.windll.kernel32.GetSystemPowerStatus(ct.byref(s)):
        return Battery(None, None)
    return Battery(s.percent if s.percent <= 100 and s.flags != 128 else None,
                   bool(s.ac) if s.ac in (0, 1) else None,
                   s.flags != 255 and bool(s.flags & 8),
                   s.remaining // 60 if s.remaining != 0xffffffff else None)
