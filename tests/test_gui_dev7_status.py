"""Text status conveys conservative detection, not unsupported certainty."""
import time
import pytest

def test_unicode_status_color_and_uncertainty(tmp_path, monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QSettings
    from PySide6.QtTest import QTest
    from PySide6.QtGui import QPalette
    from para.gui_window import Window, STYLE
    app=QApplication.instance() or QApplication([])
    app.setStyle("Fusion"); app.setStyleSheet(STYLE)
    w=Window(QSettings(str(tmp_path/"status.ini"), QSettings.Format.IniFormat))
    w.show(); app.processEvents()
    def color():
        app.processEvents()
        return w.text_status.palette().color(QPalette.ColorRole.WindowText).name()
    def wait(predicate):
        cutoff=time.monotonic()+4
        while not predicate() and time.monotonic()<cutoff:
            QTest.qWait(20)
        assert predicate()
    def unchanged_live(text, tone):
        w.source_text.setPlainText(text)
        assert color()!="#8ce7b0"  # old green must vanish on input change
        wait(lambda:w.output_text.toPlainText()==text)
        assert color()==tone
    try:
        w.text_auto_convert.setChecked(True)
        unchanged_live("မင်္ဂလာပါ","#8ce7b0")
        assert not w.convert_text_button.isEnabled()
        w.set_language("my",persist=False)
        assert color()=="#8ce7b0" and not w.convert_text_button.isEnabled()
        unchanged_live("မင်္ဂလာပါ ေတာင္","#ffdba4")
        assert w.convert_text_button.isEnabled()
        unchanged_live("မဂၤလာပါ","#ffdba4")
        w.set_language("en",persist=False)
        assert color()=="#ffdba4"
        # A manual Auto-detection operation on Unicode preserves input and green notice.
        w.text_auto_convert.setChecked(False);w.text_force.setChecked(False)
        w.source_text.setPlainText("မင်္ဂလာပါ")
        w.convert_text()
        assert color()=="#8ce7b0" and w.convert_text_button.isEnabled()
        assert w.output_text.toPlainText()=="မင်္ဂလာပါ"
        # Forced uncertain cancellation is caution, never a green success.
        monkeypatch.setattr(w,"dialog",lambda *a,**k:False)
        w.text_force.setChecked(True)
        w.convert_text()
        assert color()=="#ffdba4"
        # An actual failed live conversion renders red (not a fictitious success).
        w.text_auto_convert.setChecked(True)
        def fail(*a,**k): raise RuntimeError("test")
        monkeypatch.setattr("para.gui_window.execute",fail)
        w.source_text.setPlainText("ေတာင္")
        wait(lambda:"Auto conversion failed" in w.text_status.text())
        assert color()=="#ffadb0"
    finally:
        w.close()
