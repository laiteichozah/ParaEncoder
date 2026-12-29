import pytest
from para.gui import format_result


def test_localize_report_without_changing_data():
    value={"path":"text","status":"review_required","samples":[{"before":"unknown","after":"converted"}],"findings":[{"reason":"Possible Zawgyi","text":"unknown"}],"dry_run":True}
    output=format_result(value,"my")
    assert "ဖိုင်လမ်းကြောင်း: text" in output
    assert "ပြန်လည်စစ်ဆေးရန်လိုသည်" in output
    assert "မပြောင်းမီ: unknown" in output
    assert "ပြောင်းပြီး: converted" in output
    assert "Zawgyi ဖြစ်နိုင်သည်" in output
    assert "စာသား: unknown" in output
    assert "Path: text" in format_result(value)


def test_bilingual_window(tmp_path,monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM","offscreen")
    monkeypatch.setenv("XDG_CONFIG_HOME",str(tmp_path/"config"))
    monkeypatch.setenv("XDG_DATA_HOME",str(tmp_path/"data"))
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication,QLabel,QPushButton
    from PySide6.QtCore import QSettings,QEventLoop,QTimer
    from para.gui_window import Window
    app=QApplication.instance() or QApplication([])
    settings=QSettings(str(tmp_path/"gui.ini"),QSettings.Format.IniFormat)
    win=Window(settings);win.show()
    assert win.language=="en"
    assert win.text_force.isChecked() and win.force.isChecked()
    assert not win.history_checkbox.isChecked()
    assert not win.windowIcon().isNull()
    expected_profiles={
        "GitHub":"https://github.com/laiteichozah", "Bluesky":"https://bsky.app/profile/laitei.dev",
        "Facebook":"https://www.facebook.com/laitei.fb", "YouTube":"https://www.youtube.com/@haoleimrh",
        "Reddit":"https://www.reddit.com/user/Laitei", "Instagram":"https://www.instagram.com/laiteimrh/",
    }
    assert {name:button.property("profile_url") for name,button in win.social_buttons.items()}==expected_profiles
    assert all(button.accessibleName()==name and not button.icon().isNull() for name,button in win.social_buttons.items())
    # Simulate link activation without any network request.
    from PySide6.QtGui import QDesktopServices
    opened=[]
    monkeypatch.setattr(QDesktopServices,"openUrl",lambda url:opened.append(url.toString()) or True)
    win.social_buttons["Bluesky"].click()
    assert opened==[expected_profiles["Bluesky"]]
    assert [win.language_combo.itemText(i) for i in range(win.language_combo.count())]==["English","မြန်မာ"]
    assert "Force Zawgyi conversion" in win.text_force.text()
    assert any("Force can damage valid Unicode" in lab.text() for lab in win.findChildren(QLabel))
    win.source_text.setPlainText("မင်္ဂလာပါ")
    win.file_source.setText("my-file.txt");win.file_target.setText("output.txt")
    win.office_font.setText("Font Name")
    win.batch_source.setText("folder");win.recursive.setChecked(True)
    win.text_force.setChecked(False)
    win.output_text.setPlainText("already Unicode")
    win.language_combo.setCurrentIndex(1)
    assert win.language=="my" and win.settings_language.currentData()=="my"
    assert win.tabs.tabText(0)=="စာသား"
    assert win.tabs.tabText(4)=="အကြောင်း" and win.tabs.tabText(5)=="ဆက်တင်များ"
    assert any("အမှန်ခြစ်ကို ဖြုတ်ပါ" in lab.text() for lab in win.findChildren(QLabel))
    assert any("Unicode သို့ ပြောင်းရန်"==b.text() for b in win.findChildren(QPushButton))
    assert win.source_text.toPlainText()=="မင်္ဂလာပါ"
    assert win.output_text.toPlainText()=="already Unicode"
    assert (win.file_source.text(),win.file_target.text(),win.office_font.text(),win.batch_source.text())==("my-file.txt","output.txt","Font Name","folder")
    assert not win.text_force.isChecked() and win.force.isChecked() and win.recursive.isChecked()
    # Unchecking Force selects the original conservative Auto backend.
    win.convert_text()
    assert win.thread is None and win.output_text.toPlainText()=="မင်္ဂလာပါ"
    assert win.status.text()=="စာသား မပြောင်းလဲပါ။"
    # Actual file preview and conversion with default Force, preserving source.
    source=tmp_path/"ambiguous.txt";source.write_text("မဂၤလာပါ",encoding="utf-8")
    target=tmp_path/"result.txt"
    win.file_source.setText(str(source));win.file_target.setText(str(target));win.office_font.clear()
    def wait_worker():
        loop=QEventLoop();win.thread.finished.connect(loop.quit);QTimer.singleShot(5000,loop.quit);loop.exec()
        assert win.thread is None
    win.do_file("preview");wait_worker()
    assert win._reports[win.file_report]["changed_units"]==1 and not target.exists()
    assert "ပြောင်းလဲသော စာသားအပိုင်း: 1" in win.file_report.toPlainText()
    win.do_file("convert");wait_worker()
    assert target.read_text(encoding="utf-8")=="မင်္ဂလာပါ" and source.read_text(encoding="utf-8")=="မဂၤလာပါ"
    win.force.setChecked(False)
    source.write_text("မင်္ဂလာပါ",encoding="utf-8")
    win.do_file("preview");wait_worker()
    assert win._reports[win.file_report]["changed_units"]==0
    win.force.setChecked(True)
    win.settings_language.setCurrentIndex(0)
    assert win.language=="en" and win.language_combo.currentData()=="en" and win.status.text()=="Finished."
    assert not win.text_force.isChecked() and win.force.isChecked()
    win.language_combo.setCurrentIndex(1);settings.sync()
    win.close()
    restored=Window(QSettings(str(tmp_path/"gui.ini"),QSettings.Format.IniFormat))
    assert restored.language=="my" and restored.tabs.tabText(0)=="စာသား"
    restored.close()
