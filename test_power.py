import unittest
from unittest.mock import patch
import tempfile
import main as m
import language
from battery import Battery

class Tests(unittest.TestCase):
    def test_sound_files(self):
        import wave
        clips = set()
        for index in range(len(m.SOUNDS)):
            with wave.open(str(m.ASSETS / f"{index}.wav"), "rb") as sound:
                self.assertEqual((sound.getnchannels(), sound.getsampwidth()), (1, 2))
                rate = sound.getframerate()
                self.assertEqual(sound.getnframes(), 3 * rate)
                clip = sound.readframes(2 * rate)
                self.assertTrue(any(clip))
                self.assertFalse(any(sound.readframes(rate)))
                clips.add(clip)
        self.assertEqual(len(clips), 5)

    def test_ui_language(self):
        for langid, expected in [(0x0409,"en"), (0x0809,"en"), (0x040c,"fr"),
                                 (0x0c0c,"fr"), (0x1801,"en")]:
            with patch.object(language.ctypes.windll.kernel32, "GetUserDefaultUILanguage", return_value=langid):
                self.assertEqual(language.windows_language(), expected)

    @patch.object(language, "LANGUAGE", "fr")
    def test_alarm_fr(self):
        self.check_alarm("fr")

    @patch.object(language, "LANGUAGE", "en")
    def test_alarm_en(self):
        self.check_alarm("en")

    def check_alarm(self, lang):
        app = m.QApplication.instance() or m.QApplication([])
        app.setWindowIcon(m.QIcon(str(m.ASSETS/"power.ico")))
        for font in m.ASSETS.glob("*.otf"):
            m.QFontDatabase.addApplicationFont(str(font))
        with tempfile.TemporaryDirectory() as tmp, patch.object(m.QStandardPaths, "writableLocation",return_value=tmp), patch.object(m.battery,"read") as read, patch.object(m.winsound,"PlaySound") as play, patch.object(m.QSystemTrayIcon,"show"):
            read.return_value=Battery(100,True)
            from pathlib import Path
            (Path(tmp)/"settings.ini").write_text("[General]\nsound=1\n")
            w=m.Window()
            self.assertEqual(w.sound.currentIndex(), 0)
            self.assertEqual(w.sound.currentText(), "Descente douce" if lang=="fr" else "Soft descent")
            self.assertEqual(w.settings_button.text(), "Paramètres" if lang=="fr" else "Settings")
            self.assertEqual(w.menu.actions()[-1].text(), "Quitter" if lang=="fr" else "Quit")
            w.sound.setCurrentIndex(1)
            self.assertEqual(w.seconds.value(), 3)
            self.assertEqual(w.theme_name.text(), m.tr("Menthe"))
            self.assertEqual(len(w.theme_buttons.buttons()), 10)
            for button in w.theme_buttons.buttons():
                button.click()
                self.assertEqual(w.theme_name.text(), button.accessibleName())
                self.assertEqual(w.theme_buttons.checkedButton(), button)
                self.assertEqual(w.gauge.colors["accent"], m.THEMES[button.property("themeId")][0])
            self.assertEqual(w.theme_name.text(), m.tr("Ambre"))
            w.seconds.setValue(30)
            other = "en" if lang == "fr" else "fr"
            with patch.object(language, "LANGUAGE", other):
                reopened=m.Window()
                self.assertEqual(reopened.theme_name.text(), "Amber" if other == "en" else "Ambre")
                self.assertEqual(reopened.settings.value("theme"), "Ambre")
            self.assertEqual(reopened.seconds.value(), 30)
            w.seconds.setValue(3)
            self.assertEqual(reopened.sound.currentIndex(), 1)
            reopened.timer.stop()
            w.sound.setCurrentIndex(0)
            w.show()
            app.processEvents()
            compact = w.height()
            self.assertFalse(w.threshold.isVisible())
            w.grab().save("build/compact.png")
            w.settings_button.click()
            app.processEvents()
            self.assertTrue(w.threshold.isVisible())
            self.assertGreater(w.height(), compact + 300)
            w.grab().save(f"build/window-{lang}.png")
            w.settings_button.click()
            app.processEvents()
            self.assertEqual(w.height(), compact)
            self.assertFalse(w.panel.isVisible())
            w.open_settings()
            self.assertTrue(w.panel.isVisible())
            w.preview()
            app.processEvents()
            self.assertIn("Low battery" if lang == "en" else "Batterie faible", w.toast.info.text())
            w.toast.grab().save(f"build/toast-{lang}.png")
            self.assertEqual(w.level.fontInfo().family(),"Now")
            for i in range(5):
                w.sound.setCurrentIndex(i)
                w.listen()
                self.assertTrue(play.call_args.args[0].endswith(f"{i}.wav"))
            for i in range(4):
                w.position.setCurrentIndex(i)
                w.preview()
                area=app.primaryScreen().availableGeometry()
                self.assertEqual(w.toast.x()<area.center().x(),bool(i%2))
                self.assertEqual(w.toast.y()<area.center().y(),i>=2)
            play.reset_mock()
            w.settings_button.click()
            self.assertFalse(w.panel.isVisible())
            for n in [26,25,24,0]:
                read.return_value=Battery(n,False)
                w.refresh()
                self.assertEqual(w.ringing,n<=25)
            play.assert_called_once()
            self.assertTrue(w.toast.isVisible())
            w.settings_button.click()
            w.settings_button.click()
            play.assert_called_once()
            self.assertEqual(w.height(), compact)
            self.assertFalse(play.call_args.args[1]&m.winsound.SND_LOOP)
            self.assertTrue(w.repeat_timer.isActive())
            self.assertEqual(w.repeat_timer.interval(), 3000)
            w.seconds.setValue(1)
            from PySide6.QtTest import QTest
            QTest.qWait(700)
            play.assert_called_once()
            QTest.qWait(500)
            self.assertEqual(play.call_count, 2)
            w.seconds.setValue(3600)
            self.assertEqual(w.repeat_timer.interval(), 3600000)
            self.assertEqual(play.call_count, 2)
            self.assertFalse(w.expiry.isActive())
            read.return_value=Battery(20,True,True)
            w.refresh()
            play.assert_called_with(None,0)
            self.assertFalse(w.ringing)
            self.assertFalse(w.repeat_timer.isActive())
            self.assertTrue(w.expiry.isActive())
            self.assertFalse(Battery(None,False).low(25))
            self.assertFalse(Battery(25,None).low(25))
            w.close()
            self.assertFalse(w.settings_button.isChecked())
            self.assertFalse(w.isVisible())
            self.assertTrue(w.timer.isActive())
            w.toast.hide()
            w.timer.stop()

if __name__=="__main__":
    unittest.main()
