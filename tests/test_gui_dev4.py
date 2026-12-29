import pytest


def test_windows_taskbar_identity(monkeypatch):
    pytest.importorskip("PySide6")
    from para.gui_window import APP_ID, icon_path, set_windows_app_id
    class Shell:
        def __init__(self):self.calls=[]
        def SetCurrentProcessExplicitAppUserModelID(self, appid):
            self.calls.append(appid);return 0
    shell=Shell()
    assert set_windows_app_id("linux",shell) is False and shell.calls==[]
    assert set_windows_app_id("win32",shell) is True and shell.calls==[APP_ID]
    assert APP_ID=="Laitei.ParaEncoder"
    assert icon_path("win32").suffix==".ico" and icon_path("win32").is_file()
    assert icon_path("linux").suffix==".svg"
    class Missing:pass
    assert set_windows_app_id("win32",Missing()) is False
    class Failed:
        def SetCurrentProcessExplicitAppUserModelID(self, appid):raise OSError("API unavailable")
    assert set_windows_app_id("win32",Failed()) is False


def test_app_local_fonts_and_full_help(tmp_path,monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM","offscreen")
    monkeypatch.setenv("XDG_CONFIG_HOME",str(tmp_path/"config"))
    monkeypatch.setenv("XDG_DATA_HOME",str(tmp_path/"data"))
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QFontInfo,QRawFont,QDesktopServices
    from PySide6.QtCore import QSettings
    from para.gui_window import Window
    from para.fonts import FontInventory
    monkeypatch.setattr("para.fonts.discover_fonts",lambda:FontInventory(("Noto Sans Myanmar",),("Noto Sans Myanmar",),"test"))
    app=QApplication.instance() or QApplication([])
    win=Window(QSettings(str(tmp_path/"gui.ini"),QSettings.Format.IniFormat))
    assert set(win._registered_fonts)=={"Myanmar Para Mono","Noto Sans Myanmar","Pyidaungsu"}
    assert "Myanmar Para Mono" in win._registered_fonts["Myanmar Para Mono"]
    assert win.font().families()[0]=="Myanmar Para Mono"
    actual=QRawFont.fromFont(win.font())
    assert actual.isValid() and actual.familyName()=="Myanmar Para Mono"
    assert actual.supportsCharacter(ord("က")) and actual.supportsCharacter(ord("A"))
    from PySide6.QtWidgets import QLabel
    for tab_index in range(win.tabs.count()):
        win.tabs.setCurrentIndex(tab_index)
        labels=win.tabs.widget(tab_index).findChildren(QLabel)
        assert labels
        for label in labels:
            assert QFontInfo(label.font()).family()=="Myanmar Para Mono"
    assert "Noto Sans Myanmar" in win.font().families()
    choices={family:(idx,state) for idx,(family,state) in win._font_option_labels.items()}
    assert choices["Noto Sans Myanmar"][1]=="Installed and bundled"
    assert choices["Myanmar Para Mono"][1]=="Bundled (app-local)"
    assert choices["Pyidaungsu"][1]=="Bundled (app-local)"
    assert choices["Myanmar Text"][1]=="Not installed"
    assert not win.settings_font.model().item(choices["Myanmar Text"][0]).isEnabled()
    assert win.settings_font.currentIndex()==0
    opened=[]
    monkeypatch.setattr(QDesktopServices,"openUrl",lambda url:opened.append(url.toString()) or True)
    assert opened==[]
    win.full_help_button.click()
    assert opened==["https://laitei.dev/paraencoder?lang=en"]
    win.settings_font.setCurrentIndex(choices["Pyidaungsu"][0])
    win.set_language("my",persist=False)
    assert win.font().families()[0]=="Myanmar Para Mono"
    assert win.settings_font.currentData()=="Pyidaungsu"
    assert "အက်ပ်အတွင်းသာ ပါဝင်" in win.settings_font.currentText()
    assert "အကူအညီအပြည့်အစုံ" in win.full_help_button.text()
    win.full_help_button.click()
    assert opened[-1]=="https://laitei.dev/paraencoder?lang=my"
    dialogs=[]
    monkeypatch.setattr(win,"dialog",lambda title,message,**kwargs:dialogs.append((title,message)))
    # Save explicitly selected bundled font: no implicit OS-font installation.
    win.save_font_choice()
    from para.fonts import saved_font
    assert saved_font()=="Pyidaungsu" and dialogs
    assert "သီးခြား ထည့်သွင်းပါ" in dialogs[-1][1]
    assert win.settings_font.currentData()=="Pyidaungsu"
    win.close()
