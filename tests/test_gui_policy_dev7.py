"""First-run desktop consent is explicit, bilingual, versioned and local."""
import time

import pytest


def setup_app(tmp_path,monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM","offscreen")
    monkeypatch.setenv("XDG_CONFIG_HOME",str(tmp_path/"config"))
    monkeypatch.setenv("XDG_DATA_HOME",str(tmp_path/"data"))
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QSettings
    app=QApplication.instance() or QApplication([])
    return app,QSettings(str(tmp_path/"policy.ini"),QSettings.Format.IniFormat)


def test_policy_modal_bilingual_unchecked_and_read_only(tmp_path,monkeypatch):
    app,settings=setup_app(tmp_path,monkeypatch)
    from para.gui_policy import PolicyDialog,POLICY_VERSION
    dialog=PolicyDialog()
    dialog.show();app.processEvents()
    assert dialog.isModal()
    assert dialog.windowTitle()=="Terms of Use and Privacy Policy"
    assert dialog.version.text().endswith(POLICY_VERSION)
    assert [dialog.language_selector.itemText(i) for i in range(2)]==["English","မြန်မာ"]
    assert dialog.terms_document.isReadOnly() and dialog.privacy_document.isReadOnly()
    assert "MIT License" in dialog.terms_document.toPlainText()
    assert "Force can corrupt valid Unicode" in dialog.terms_document.toPlainText()
    assert "Detection is heuristic" in dialog.terms_document.toPlainText()
    assert "Auto mode leaves likely Unicode" in dialog.terms_document.toPlainText()
    assert "OFF by default" in dialog.privacy_document.toPlainText()
    assert "file basenames" in dialog.privacy_document.toPlainText()
    assert "does not upload" in dialog.privacy_document.toPlainText()
    assert "typed or pasted text and supported files locally" in dialog.privacy_document.toPlainText()
    assert not dialog.consent.isChecked() and not dialog.accept_button.isEnabled()
    # Programmatic acceptance and Enter cannot bypass the explicit checkbox.
    dialog.accept()
    assert dialog.isVisible()
    dialog.consent.setChecked(True)
    assert dialog.accept_button.isEnabled()
    dialog.language_selector.setCurrentIndex(1)
    assert dialog.language=="my"
    assert dialog.documents.tabText(0)=="အသုံးပြုမှု စည်းကမ်းချက်များ"
    assert dialog.documents.tabText(1)=="ကိုယ်ရေးအချက်အလက် မူဝါဒ"
    assert "MIT License" in dialog.terms_document.toPlainText()
    assert "၂၀၀" in dialog.privacy_document.toPlainText()
    assert not dialog.consent.isChecked() and not dialog.accept_button.isEnabled()
    dialog.language_selector.setCurrentIndex(0)
    assert dialog.documents.tabText(0)=="Terms of Use"
    # Both documents are actually scrollable at the dialog's minimum size.
    dialog.resize(620,420);app.processEvents()
    assert dialog.terms_document.verticalScrollBar().maximum()>0
    dialog.documents.setCurrentIndex(1);app.processEvents()
    assert dialog.privacy_document.verticalScrollBar().maximum()>0
    dialog.close()
    assert not settings.allKeys()


def schedule_policy_action(action):
    """Perform an action on the genuine startup modal in its nested Qt loop."""
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QTimer
    from para.gui_policy import PolicyDialog
    app=QApplication.instance();deadline=time.monotonic()+8
    outcome=[]
    def do():
        dialog=next((w for w in app.topLevelWidgets() if isinstance(w,PolicyDialog) and w.isVisible()),None)
        if dialog is None:
            if time.monotonic()<deadline:QTimer.singleShot(20,do)
            else:app.quit()
            return
        action(dialog);outcome.append(True)
    QTimer.singleShot(0,do)
    return outcome


@pytest.mark.parametrize("exit_action",["decline","close"])
def test_real_cli_gui_entrypoint_exits_before_window_on_decline_or_close(tmp_path,monkeypatch,exit_action):
    app,settings=setup_app(tmp_path,monkeypatch)
    from para import gui_window
    from para.cli import main
    from para.gui_policy import ACCEPTED_VERSION_KEY
    opened=[]
    def forbidden_window(*args):
        opened.append(True)
        raise AssertionError("Main Window cannot open without consent")
    monkeypatch.setattr(gui_window,"Window",forbidden_window)
    monkeypatch.setattr(gui_window,"QSettings",lambda *a:settings)
    def decline(dialog):
        assert not dialog.consent.isChecked()
        if exit_action=="decline":dialog.decline_button.click()
        else:dialog.close()
    actions=schedule_policy_action(decline)
    assert main(["--gui"])==0
    assert actions==[True] and not opened
    assert settings.value(ACCEPTED_VERSION_KEY,None) is None


def test_real_cli_gui_entrypoint_accepts_then_remembers_exact_version(tmp_path,monkeypatch):
    app,settings=setup_app(tmp_path,monkeypatch)
    from PySide6.QtCore import QTimer,QSettings
    from para import gui_window,gui_policy
    from para.cli import main
    opened=[]
    class OpenWindow:
        def __init__(self,current):
            opened.append(current.value(gui_policy.ACCEPTED_VERSION_KEY))
            assert current.value("language")=="my"
        def show(self):
            QTimer.singleShot(0,app.quit)
    monkeypatch.setattr(gui_window,"Window",OpenWindow)
    monkeypatch.setattr(gui_window,"QSettings",lambda *a:settings)
    # An older accepted version must prompt again.
    settings.setValue(gui_policy.ACCEPTED_VERSION_KEY,"obsolete")
    def accept(dialog):
        assert not dialog.consent.isChecked() and not dialog.accept_button.isEnabled()
        dialog.language_selector.setCurrentIndex(1)
        dialog.consent.setChecked(True)
        dialog.accept_button.click()
    actions=schedule_policy_action(accept)
    assert main(["--gui"])==0 and actions==[True]
    assert opened==[gui_policy.POLICY_VERSION]
    settings.sync()
    assert set(settings.allKeys())=={gui_policy.ACCEPTED_VERSION_KEY,"language"}
    reloaded=QSettings(settings.fileName(),QSettings.Format.IniFormat)
    assert gui_policy.policy_accepted(reloaded)
    # Next launch must not display a modal for the already accepted version.
    class ForbiddenDialog:
        def __init__(self,*args,**kwargs):pytest.fail("Already accepted version prompted again")
    monkeypatch.setattr(gui_policy,"PolicyDialog",ForbiddenDialog)
    monkeypatch.setattr(gui_window,"QSettings",lambda *a:reloaded)
    assert main(["--gui"])==0
    assert opened==[gui_policy.POLICY_VERSION,gui_policy.POLICY_VERSION]


def test_help_and_about_review_does_not_change_consent(tmp_path,monkeypatch):
    app,settings=setup_app(tmp_path,monkeypatch)
    from para.gui_window import Window
    from para.gui_policy import PolicyDialog,ACCEPTED_VERSION_KEY,POLICY_VERSION
    from PySide6.QtWidgets import QPushButton
    settings.setValue(ACCEPTED_VERSION_KEY,POLICY_VERSION)
    settings.setValue("language","en")
    w=Window(settings);w.show();app.processEvents()
    for idx in (3,4):  # Help and About are separate review entrypoints.
        w.tabs.setCurrentIndex(idx)
        buttons=[b for b in w.tabs.widget(idx).findChildren(QPushButton) if b.text()=="Terms of Use & Privacy Policy"]
        assert len(buttons)==1
        def review(dialog):
            assert dialog.review and dialog.accept_button.isHidden() and dialog.consent.isHidden()
            assert dialog.terms_document.isReadOnly() and dialog.privacy_document.isReadOnly()
            dialog.language_selector.setCurrentIndex(1)
            assert dialog.documents.tabText(1)=="ကိုယ်ရေးအချက်အလက် မူဝါဒ"
            assert dialog.decline_button.text()=="ပိတ်ရန်"
            dialog.decline_button.click()
        actions=schedule_policy_action(review)
        buttons[0].click()
        assert actions==[True]
        assert settings.value(ACCEPTED_VERSION_KEY)==POLICY_VERSION and settings.value("language")=="en"
    w.close()


def test_policy_preferences_failure_reported_not_as_persisted(tmp_path,monkeypatch):
    app,settings=setup_app(tmp_path,monkeypatch)
    from PySide6.QtCore import QSettings
    from PySide6.QtWidgets import QMessageBox
    from para.gui_policy import confirm_startup_policy,ACCEPTED_VERSION_KEY,POLICY_VERSION
    class FailedSettings:
        def __init__(self):self.values={}
        def value(self,key,default=None,**kwargs):return self.values.get(key,default)
        def setValue(self,key,value):self.values[key]=value
        def sync(self):pass
        def status(self):return QSettings.Status.AccessError
    written=FailedSettings();notices=[]
    monkeypatch.setattr(QMessageBox,"information",lambda parent,title,message:notices.append((title,message)))
    actions=schedule_policy_action(lambda dialog:(dialog.consent.setChecked(True),dialog.accept_button.click()))
    assert confirm_startup_policy(written) and actions==[True]
    assert written.values[ACCEPTED_VERSION_KEY]==POLICY_VERSION
    assert notices and "could not be saved" in notices[0][1]
