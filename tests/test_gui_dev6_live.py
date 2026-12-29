"""Live conversion is opt-in, local, debounced and revision-safe."""
import threading
import time

import pytest


def new_window(tmp_path,monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM","offscreen")
    monkeypatch.setenv("XDG_CONFIG_HOME",str(tmp_path/"config"))
    monkeypatch.setenv("XDG_DATA_HOME",str(tmp_path/"data"))
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QSettings
    from para.gui_window import Window
    app=QApplication.instance() or QApplication([])
    settings=QSettings(str(tmp_path/"gui.ini"),QSettings.Format.IniFormat)
    return app,Window(settings)


def wait_for(predicate,timeout=5):
    from PySide6.QtTest import QTest
    end=time.monotonic()+timeout
    while not predicate() and time.monotonic()<end:
        QTest.qWait(25)
    assert predicate(), "Timed out waiting for GUI update"


def test_live_paste_type_force_auto_persist_and_manual(tmp_path,monkeypatch):
    app,w=new_window(tmp_path,monkeypatch)
    from PySide6.QtTest import QTest
    from para.convert import zg_to_unicode
    from para.gui import execute as original
    calls=[]
    monkeypatch.setattr("para.gui_window.execute",lambda op,data,progress=lambda *x:None:
        calls.append((op,dict(data))) or original(op,data,progress))
    raw="ေတာင္"
    assert not w.text_auto_convert.isChecked()
    assert w.text_force.isChecked()
    # User explicitly pastes; clipboard is never polled by auto conversion.
    app.clipboard().setText(raw)
    w.source_text.paste()
    QTest.qWait(w.LIVE_DELAY_MS+100)
    assert calls==[] and w.output_text.toPlainText()==""
    w.text_auto_convert.setChecked(True)
    # Rapid edits are collapsed into one latest-revision conversion.
    w.source_text.insertPlainText(" ")
    QTest.qWait(40)
    w.source_text.insertPlainText(raw)
    latest=raw+" "+raw
    assert w.source_text.toPlainText()==latest
    wait_for(lambda:w.output_text.toPlainText()==zg_to_unicode(latest,force=True))
    assert calls==[("text",{"text":latest,"force":True})]
    assert w.source_text.toPlainText()==latest
    # Force change invalidates prior output and triggers a new conversion in Auto detector mode.
    w.text_force.setChecked(False)
    assert w.output_text.toPlainText()==""
    wait_for(lambda:w.output_text.toPlainText()==zg_to_unicode(latest,force=False))
    assert calls[-1]==("text",{"text":latest,"force":False})
    assert w.source_text.toPlainText()==latest
    # A language switch preserves input and result and never initiates clipboard/file operations.
    before=len(calls)
    output=w.output_text.toPlainText()
    w.set_language("my",persist=False)
    assert "အလိုအလျောက်" in w.text_auto_convert.text()
    assert w.output_text.toPlainText()==output
    assert w.source_text.toPlainText()==latest
    QTest.qWait(w.LIVE_DELAY_MS+100)
    assert len(calls)==before
    # Preserve the user's Opt-in across relaunch without storing their input text.
    w.settings.sync();w.close()
    from para.gui_window import Window
    restored=Window(w.settings)
    assert restored.text_auto_convert.isChecked() and not restored.source_text.toPlainText()
    restored.text_auto_convert.setChecked(False)
    restored.source_text.setPlainText(raw)
    QTest.qWait(restored.LIVE_DELAY_MS+100)
    assert restored.output_text.toPlainText()==""
    restored.convert_text()
    wait_for(lambda:restored.thread is None)
    assert restored.output_text.toPlainText()==zg_to_unicode(raw,force=True)
    assert restored.source_text.toPlainText()==raw
    restored.close();app.clipboard().clear()


def test_live_clear_toggle_and_large_text(tmp_path,monkeypatch):
    app,w=new_window(tmp_path,monkeypatch)
    from PySide6.QtTest import QTest
    from para.gui import execute as original
    calls=[]
    monkeypatch.setattr("para.gui_window.execute",lambda op,data,progress=lambda *x:None:
        calls.append((op,dict(data))) or original(op,data,progress))
    w.text_auto_convert.setChecked(True)
    w.source_text.setPlainText("မဂၤလာပါ")
    w.clear_text()
    QTest.qWait(w.LIVE_DELAY_MS+100)
    assert not calls and not w.output_text.toPlainText() and not w.source_text.toPlainText()
    w.source_text.setPlainText("မဂၤလာပါ")
    w.text_auto_convert.setChecked(False)
    QTest.qWait(w.LIVE_DELAY_MS+100)
    assert not calls and not w.output_text.toPlainText()
    w.text_auto_convert.setChecked(True)
    big="ေတာင္ "*(w.LIVE_TEXT_LIMIT//5+1)
    w.source_text.setPlainText(big)
    QTest.qWait(w.LIVE_DELAY_MS+100)
    assert not calls and not w.output_text.toPlainText()
    assert "Long text: use Convert to Unicode manually." in w.text_status.text()
    # Manual conversion is still available for the same large input, including while live is on.
    w.convert_text()
    wait_for(lambda:w.thread is None)
    assert calls==[("text",{"text":big,"force":True})]
    from para.convert import zg_to_unicode
    assert w.source_text.toPlainText()==big and w.output_text.toPlainText()==zg_to_unicode(big,force=True)
    w.close()


def test_live_does_not_publish_stale_manual_result(tmp_path,monkeypatch):
    app,w=new_window(tmp_path,monkeypatch)
    from para.gui import execute as original
    from PySide6.QtTest import QTest
    raw="ျမန္မာ"
    latest="ေတာင္"
    entered=threading.Event();release=threading.Event()
    calls=[]
    def slow_manual(op,data,*args):
        calls.append((op,dict(data)))
        if args:
            entered.set()
            if not release.wait(5):raise RuntimeError("Test worker did not release")
        return original(op,data,*args)
    monkeypatch.setattr("para.gui_window.execute",slow_manual)
    w.text_auto_convert.setChecked(True)
    w.source_text.setPlainText(raw)
    w.convert_text()
    try:
        wait_for(entered.is_set)
        w.source_text.setPlainText(latest)
        QTest.qWait(w.LIVE_DELAY_MS+100)
        assert not w.output_text.toPlainText()
        assert calls==[("text",{"text":raw,"force":True})]
        release.set()
        wait_for(lambda:w.thread is None)
        # Stale manual result is discarded, not shown while waiting for latest live revision.
        assert w.output_text.toPlainText()=="" or w.output_text.toPlainText()=="တောင်"
        wait_for(lambda:w.output_text.toPlainText()=="တောင်")
        assert calls==[("text",{"text":raw,"force":True}),("text",{"text":latest,"force":True})]
        assert w.source_text.toPlainText()==latest
    finally:
        release.set()
        wait_for(lambda:w.thread is None)
        w.close()


def test_live_only_converts_clear_zawgyi_and_button_safety(tmp_path,monkeypatch):
    app,w=new_window(tmp_path,monkeypatch)
    from para.gui import execute as original
    from PySide6.QtTest import QTest
    calls=[]
    monkeypatch.setattr("para.gui_window.execute",lambda op,data,progress=lambda *x:None:
        calls.append((op,dict(data))) or original(op,data,progress))
    def fail_dialog(*args,**kwargs):
        pytest.fail("Live mode must not open a confirmation dialog")
    monkeypatch.setattr(w,"dialog",fail_dialog)
    w.text_auto_convert.setChecked(True)
    cases=[
        ("မင်္ဂလာပါ","Already appears to be Unicode",False),
        ("Hello world","No Myanmar script detected",False),
        ("မဂၤလာပါ","Mixed or uncertain text left unchanged",True),
        ("မင်္ဂလာပါ ေတာင္","Mixed or uncertain text left unchanged",True),
        ("ၵႂၢမ်းတႆး","Mixed or uncertain text left unchanged",True),
    ]
    for text,notice,enabled in cases:
        w.source_text.setPlainText(text)
        assert w.convert_text_button.isEnabled()  # input change clears old classification
        wait_for(lambda:w.output_text.toPlainText()==text)
        assert notice in w.text_status.text()
        assert w.convert_text_button.isEnabled() is enabled
        assert w.source_text.toPlainText()==text
    assert not calls
    w.source_text.setPlainText("ေတာင္")
    wait_for(lambda:w.output_text.toPlainText()=="တောင်")
    assert calls==[("text",{"text":"ေတာင္","force":True})]
    assert w.convert_text_button.isEnabled()
    w.source_text.setPlainText("မင်္ဂလာပါ")
    # Even an immediate click before the debounce expires cannot force Unicode.
    assert w.convert_text_button.isEnabled()
    w.convert_text()
    assert w.thread is None and w.output_text.toPlainText()=="မင်္ဂလာပါ"
    assert not w.convert_text_button.isEnabled()
    assert calls==[("text",{"text":"ေတာင္","force":True})]
    w.text_auto_convert.setChecked(False)
    assert w.convert_text_button.isEnabled()
    w.close()


def test_manual_force_preflight_cancel_and_confirm(tmp_path,monkeypatch):
    app,w=new_window(tmp_path,monkeypatch)
    from para.gui import execute as original
    from PySide6.QtWidgets import QMessageBox
    calls=[];dialogs=[]
    monkeypatch.setattr("para.gui_window.execute",lambda op,data,progress=lambda *x:None:
        calls.append((op,dict(data))) or original(op,data,progress))
    def cancel(box):
        dialogs.append((box.windowTitle(),box.text(),box.defaultButton(),box.button(QMessageBox.StandardButton.Cancel)))
        assert box.defaultButton()==box.button(QMessageBox.StandardButton.Cancel)
        assert box.escapeButton()==box.button(QMessageBox.StandardButton.Cancel)
        return QMessageBox.StandardButton.Cancel
    monkeypatch.setattr(QMessageBox,"exec",cancel)
    w.convert_text()  # empty input
    assert not dialogs and not calls
    for source in ("မင်္ဂလာပါ","မဂၤလာပါ","မင်္ဂလာပါ ေတာင္","ၵႂၢမ်းတႆး"):
        w.source_text.setPlainText(source);w.output_text.setPlainText("Preserve previous result")
        w.convert_text()
        assert w.source_text.toPlainText()==source and w.output_text.toPlainText()=="Preserve previous result"
        assert w.thread is None
    assert len(dialogs)==4 and not calls
    # Unicode and uncertain/mixed scripts are never changed by manual Auto detector mode.
    w.text_force.setChecked(False)
    for source in ("မင်္ဂလာပါ","မင်္ဂလာပါ ေတာင္","မဂၤလာပါ","ၵႂၢမ်းတႆး","plain English"):
        w.source_text.setPlainText(source);w.convert_text()
        assert w.output_text.toPlainText()==source and w.thread is None
    assert len(dialogs)==4 and not calls
    # Explicit Force confirmation remains available when detector is uncertain.
    w.set_language("my",persist=False);w.text_force.setChecked(True);w.source_text.setPlainText("မဂၤလာပါ")
    def approve(box):
        assert "အတည်ပြု" in box.windowTitle()
        assert "ပျက်စီးစေနိုင်" in box.text()
        assert box.defaultButton()==box.button(QMessageBox.StandardButton.Cancel)
        return QMessageBox.StandardButton.Yes
    monkeypatch.setattr(QMessageBox,"exec",approve)
    w.convert_text();wait_for(lambda:w.thread is None)
    assert w.output_text.toPlainText()=="မင်္ဂလာပါ" and w.source_text.toPlainText()=="မဂၤလာပါ"
    assert calls==[("text",{"text":"မဂၤလာပါ","force":True})]
    w.close()
