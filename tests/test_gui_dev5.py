"""Font source links and offline manual install are click-only."""
import pytest


def test_individual_font_links_and_local_files(tmp_path,monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM","offscreen")
    monkeypatch.setenv("XDG_CONFIG_HOME",str(tmp_path/"config"))
    monkeypatch.setenv("XDG_DATA_HOME",str(tmp_path/"data"))
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QSettings
    from PySide6.QtGui import QDesktopServices
    from para.gui_window import Window,FONT_SOURCES
    from para.bundled_fonts import font_assets
    from para.fonts import FontInventory
    monkeypatch.setattr("para.fonts.discover_fonts",lambda:FontInventory((),(),"test"))
    app=QApplication.instance() or QApplication([])
    opened=[]
    monkeypatch.setattr(QDesktopServices,"openUrl",lambda url:opened.append(url) or True)
    win=Window(QSettings(str(tmp_path/"gui.ini"),QSettings.Format.IniFormat))
    assert not opened, "Opening Settings must not open a website or font viewer"
    assert set(win.font_source_buttons)==set(win.font_file_buttons)==set(font_assets())
    expected={
      "Myanmar Para Mono":"https://laitei.dev/font-specimen#download",
      "Noto Sans Myanmar":"https://fonts.google.com/noto/specimen/Noto+Sans+Myanmar",
      "Pyidaungsu":"https://mcf.org.mm/pyidaungsu-font",
    }
    assert FONT_SOURCES==expected
    for family,url in expected.items():
        win.font_source_buttons[family].click()
        assert opened[-1].scheme()=="https" and opened[-1].toString()==url
        win.font_file_buttons[family].click()
        assert opened[-1].isLocalFile()
        assert opened[-1].toLocalFile()==str(font_assets()[family].resolve())
    assert len(opened)==6
    win.set_language("my",persist=False)
    assert len(opened)==6
    assert "တရားဝင်" in win.font_source_buttons["Myanmar Para Mono"].text()
    assert "TTF" in win.font_file_buttons["Pyidaungsu"].text()
    assert "Noto Sans Myanmar" in win.font_file_buttons["Noto Sans Myanmar"].accessibleName()
    win.close()


def test_refresh_font_status_reads_system_only_and_preserves_choice(tmp_path,monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM","offscreen")
    monkeypatch.setenv("XDG_CONFIG_HOME",str(tmp_path/"config"))
    monkeypatch.setenv("XDG_DATA_HOME",str(tmp_path/"data"))
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QSettings
    from PySide6.QtGui import QDesktopServices
    from para.gui_window import Window
    from para.fonts import FontInventory,saved_font
    inventories=[FontInventory((),(),"test")]
    monkeypatch.setattr("para.fonts.discover_fonts",lambda:inventories[-1])
    opened=[]
    monkeypatch.setattr(QDesktopServices,"openUrl",lambda url:opened.append(url) or True)
    app=QApplication.instance() or QApplication([])
    win=Window(QSettings(str(tmp_path/"gui.ini"),QSettings.Format.IniFormat))
    choices=lambda:{name:(idx,state) for idx,(name,state) in win._font_option_labels.items()}
    assert choices()["Myanmar Para Mono"][1]=="Bundled (app-local)"
    assert choices()["Myanmar Text"][1]=="Not installed"
    win.settings_font.setCurrentIndex(choices()["Myanmar Para Mono"][0])
    inventories.append(FontInventory(("Myanmar Para Mono","Myanmar Text"),None,"Windows registry"))
    win.refresh_font_status()
    assert choices()["Myanmar Para Mono"][1]=="Installed and bundled"
    assert choices()["Myanmar Text"][1]=="Installed"
    assert win.settings_font.currentData()=="Myanmar Para Mono"
    assert win.status.text()=="Installed font status refreshed."
    assert saved_font() is None
    assert not opened
    win.set_language("my",persist=False)
    win.refresh_font_status()
    assert "စက်တွင်တင်ထားပြီး" in win.settings_font.currentText()
    assert win.settings_font.currentData()=="Myanmar Para Mono"
    win.close()
