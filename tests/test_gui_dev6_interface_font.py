"""Interface font is local, live, and independent of the Office font choice."""
import pytest


def setup_window(tmp_path,monkeypatch,saved=None):
    monkeypatch.setenv("QT_QPA_PLATFORM","offscreen")
    monkeypatch.setenv("XDG_CONFIG_HOME",str(tmp_path/"config"))
    monkeypatch.setenv("XDG_DATA_HOME",str(tmp_path/"data"))
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QSettings
    from para.gui_window import Window,STYLE
    from para.fonts import FontInventory
    monkeypatch.setattr("para.fonts.discover_fonts",lambda:FontInventory((),(),"test"))
    app=QApplication.instance() or QApplication([])
    app.setStyle("Fusion");app.setStyleSheet(STYLE)
    settings=QSettings(str(tmp_path/"gui-font.ini"),QSettings.Format.IniFormat)
    if saved is not None:settings.setValue("interface_font",saved)
    w=Window(settings);w.show();app.processEvents()
    return app,w


def assert_font(app,w,expected):
    from PySide6.QtGui import QFontInfo,QRawFont
    from PySide6.QtWidgets import QLabel,QPushButton,QPlainTextEdit
    assert QFontInfo(app.font()).family()==expected
    assert QFontInfo(w.font()).family()==expected
    raw=QRawFont.fromFont(w.font())
    assert raw.isValid() and raw.familyName()==expected
    assert raw.supportsCharacter(ord("က"))
    for idx in range(w.tabs.count()):
        w.tabs.setCurrentIndex(idx);app.processEvents()
        widgets=[item for kind in (QLabel,QPushButton,QPlainTextEdit) for item in w.tabs.widget(idx).findChildren(kind)]
        assert widgets
        for widget in widgets:
            assert QFontInfo(widget.font()).family()==expected, (idx,type(widget).__name__,getattr(widget,"text",lambda:"")())
    assert QFontInfo(w.brand_heading.font()).family()=="Myanmar Para Mono"
    assert QFontInfo(w.brand_heading.font()).styleName()=="Bold"
    brand=QRawFont.fromFont(w.brand_heading.font())
    assert brand.familyName()=="Myanmar Para Mono" and brand.styleName()=="Bold"
    assert w.brand_icon.width()==w.brand_icon.height()==64


def test_interface_font_choices_actual_family_and_persistence(tmp_path,monkeypatch):
    app,w=setup_window(tmp_path,monkeypatch)
    from para.gui_window import Window
    from para.fonts import saved_font
    assert w.interface_font_combo.currentData()=="Myanmar Para Mono"
    assert_font(app,w,"Myanmar Para Mono")
    txt=w.interface_font_combo.findData("Myanmar Text")
    assert txt>=0 and not w.interface_font_combo.model().item(txt).isEnabled()
    assert "Not installed" in w.interface_font_combo.itemText(txt)
    w.source_text.setPlainText("မဂၤလာပါ");w.output_text.setPlainText("မင်္ဂလာပါ")
    w.settings_font.setCurrentIndex(w.settings_font.findData("Pyidaungsu"))
    w.office_font.setText("Noto Sans Myanmar")
    revision=w._text_revision
    for family in ("Pyidaungsu","Noto Sans Myanmar","Myanmar Para Mono"):
        w.interface_font_combo.setCurrentIndex(w.interface_font_combo.findData(family));app.processEvents()
        assert w.interface_font_combo.currentData()==family
        assert_font(app,w,family)
        assert w.source_text.toPlainText()=="မဂၤလာပါ" and w.output_text.toPlainText()=="မင်္ဂလာပါ"
        assert w._text_revision==revision
        assert w.settings_font.currentData()=="Pyidaungsu" and w.office_font.text()=="Noto Sans Myanmar"
        assert saved_font() is None
        assert w.settings.value("interface_font")==family
    w.interface_font_combo.setCurrentIndex(w.interface_font_combo.findData("Noto Sans Myanmar"))
    w.set_language("my",persist=False);app.processEvents()
    assert_font(app,w,"Noto Sans Myanmar")
    assert w.interface_font_combo.currentData()=="Noto Sans Myanmar"
    assert "မျက်နှာပြင်ဖောင့်" in w.interface_font_status.text()
    # Disabled choices cannot be applied or persisted even programmatically.
    w.interface_font_combo.setCurrentIndex(w.interface_font_combo.findData("Myanmar Text"))
    assert w.interface_font_combo.currentData()=="Noto Sans Myanmar"
    w.settings.sync();settings=w.settings;w.close()
    restored=Window(settings);restored.show();app.processEvents()
    assert restored.interface_font_combo.currentData()=="Noto Sans Myanmar"
    assert_font(app,restored,"Noto Sans Myanmar")
    assert restored.source_text.toPlainText()=="" and restored.output_text.toPlainText()==""
    assert saved_font() is None
    restored.close()


def test_saved_unavailable_font_falls_back_without_os_install(tmp_path,monkeypatch):
    app,w=setup_window(tmp_path,monkeypatch,saved="Myanmar Text")
    assert w.interface_font_combo.currentData()=="Myanmar Para Mono"
    assert "Saved interface font unavailable" in w.interface_font_status.text()
    assert w.settings.value("interface_font")=="Myanmar Text"
    assert_font(app,w,"Myanmar Para Mono")
    w.close()


def test_registration_failure_falls_back(tmp_path,monkeypatch):
    app,w=setup_window(tmp_path,monkeypatch)
    from para.gui_window import Window
    from PySide6.QtGui import QFontInfo
    from PySide6.QtCore import QSettings
    registered=w._registered_fonts
    w.close()
    # Deliberately simulate missing registered Mono, no OS fonts in inventory.
    monkeypatch.setattr("para.gui_window.application_font_families",lambda app:{"Noto Sans Myanmar":registered["Noto Sans Myanmar"]})
    recovered=Window(QSettings(str(tmp_path/"fallback.ini"),QSettings.Format.IniFormat))
    assert recovered.interface_font_combo.currentData()=="Noto Sans Myanmar"
    assert QFontInfo(recovered.font()).family()=="Noto Sans Myanmar"
    assert recovered.settings.value("interface_font",None) is None
    assert not recovered.interface_font_combo.model().item(recovered.interface_font_combo.findData("Myanmar Para Mono")).isEnabled()
    recovered.close()
