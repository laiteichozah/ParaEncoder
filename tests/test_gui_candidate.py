from pathlib import Path
import pytest
from para.gui import execute
from para.convert import zg_to_unicode
from para.cli import main

def test_text_auto_and_force():
    unicode="မင်္ဂလာပါ"
    raw="မဂၤလာပါ"
    assert execute("text",{"text":unicode})["text"]==unicode
    assert execute("text",{"text":raw,"force":True})["text"]==unicode

def test_file_and_output_safety(tmp_path):
    source=tmp_path/"in.txt";source.write_text("မဂၤလာပါ",encoding="utf-8")
    target=tmp_path/"out.txt"
    result=execute("convert",{"source":str(source),"target":str(target),"force":True})
    assert result["output"]==str(target)
    assert target.read_text(encoding="utf-8")=="မင်္ဂလာပါ"
    assert source.read_text(encoding="utf-8")=="မဂၤလာပါ"
    with pytest.raises(FileExistsError):
        execute("convert",{"source":str(source),"target":str(target)})
    with pytest.raises(ValueError):
        execute("convert",{"source":str(source),"target":str(source),"overwrite":True})

def test_preview_and_verification(tmp_path):
    p=tmp_path/"in.txt";p.write_text("မဂၤလာပါ",encoding="utf-8")
    assert execute("preview",{"source":str(p),"force":True})["changed_units"]==1
    assert isinstance(execute("verify",{"source":str(p)}),dict)
    assert isinstance(execute("quality",{"source":str(p)}),dict)
    assert isinstance(execute("review",{"source":str(p)}),dict)
    assert p.read_text(encoding="utf-8")=="မဂၤလာပါ"

def test_batch_real_progress(tmp_path):
    folder=tmp_path/"in";folder.mkdir()
    p=folder/"one.txt";p.write_text("မဂၤလာပါ",encoding="utf-8")
    output=tmp_path/"out";events=[]
    execute("batch",{"source":str(folder),"target":str(output),"force":True},lambda *e:events.append(e))
    assert (output/"one.txt").read_text(encoding="utf-8")=="မင်္ဂလာပါ"
    assert p.read_text(encoding="utf-8")=="မဂၤလာပါ"
    assert events[-1][:2]==(1,1)

def test_gui_entrypoint(monkeypatch):
    monkeypatch.setattr("para.gui.launch",lambda:17)
    assert main(["--gui"])==17
    assert main(["gui"])==17

def test_qt_window_text(tmp_path,monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM","offscreen")
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QEventLoop, QTimer
    from para.gui_window import Window
    app=QApplication.instance() or QApplication([])
    win=Window();win.show();win.source_text.setPlainText("မဂၤလာပါ")
    monkeypatch.setattr(win,"dialog",lambda title,message,**kwargs:True)
    win.text_force.setChecked(True);win.convert_text()
    loop=QEventLoop()
    win.thread.finished.connect(loop.quit);QTimer.singleShot(5000,loop.quit);loop.exec()
    assert win.thread is None
    assert win.output_text.toPlainText()=="မင်္ဂလာပါ"
    assert win.tabs.count()==6
    win.close()

def test_gui_from_startup(monkeypatch):
    answers=iter(["g","0"]); monkeypatch.setattr("builtins.input",lambda *_:next(answers))
    calls=[];monkeypatch.setattr("para.gui.launch",lambda:calls.append(True) or 0)
    assert main([])==0 and calls==[True]

def test_headless_gui_returns_gracefully(monkeypatch):
    import sys
    if not sys.platform.startswith("linux"):pytest.skip("Linux check")
    for v in ("DISPLAY","WAYLAND_DISPLAY","QT_QPA_PLATFORM","TERMUX_VERSION"):monkeypatch.delenv(v,raising=False)
    from para.gui import launch
    assert launch()==2

def test_human_readable_report():
    from para.gui import format_result
    text=format_result({"changed_units":2,"quality":{"status":"pass"},"dry_run":True})
    assert text=="Changed units: 2\nQuality:\n  Status: pass\nDry run: Yes"
