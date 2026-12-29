"""The GUI brand uses an actual bold face beside a centered, enlarged logo."""
import pytest


def test_brand_real_bold_and_center_alignment(tmp_path,monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM","offscreen")
    monkeypatch.setenv("XDG_CONFIG_HOME",str(tmp_path/"config"))
    monkeypatch.setenv("XDG_DATA_HOME",str(tmp_path/"data"))
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QSettings,QSize
    from PySide6.QtGui import QFontInfo,QRawFont,QFont,QFontMetrics,QFontDatabase
    from para.gui_window import Window,application_font_families,interface_font
    app=QApplication.instance() or QApplication([])
    registered=application_font_families(app)
    app.setFont(interface_font(app.font(),registered))
    assert "Bold" in QFontDatabase.styles("Myanmar Para Mono")
    win=Window(QSettings(str(tmp_path/"gui.ini"),QSettings.Format.IniFormat))
    win.resize(780,600);win.show()
    for lang in ("en","my"):
        win.set_language(lang,persist=False);app.processEvents()
        title=win.brand_heading
        logo=win.brand_icon
        assert title.text()=="ParaEncoder"
        info=QFontInfo(title.font())
        raw=QRawFont.fromFont(title.font())
        assert info.family()=="Myanmar Para Mono" and info.weight()>=QFont.Weight.Bold
        assert raw.isValid() and raw.familyName()=="Myanmar Para Mono" and raw.styleName()=="Bold"
        assert title.width()>=QFontMetrics(title.font()).horizontalAdvance(title.text())
        assert logo.size()==QSize(64,64) and not logo.pixmap().isNull()
        assert abs(logo.geometry().center().y()-title.geometry().center().y())<=1
        assert QFontInfo(win.source_text.font()).weight()<QFont.Weight.Bold
    win.close()
