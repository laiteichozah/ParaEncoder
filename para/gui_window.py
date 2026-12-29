"""Qt Widgets desktop frontend for ParaEncoder; local, no telemetry."""
from __future__ import annotations
import sys
import html
from pathlib import Path
from PySide6.QtCore import QObject, QThread, Signal, Slot, QSettings, Qt, QUrl, QSize, QTimer
from PySide6.QtGui import QIcon, QFont, QFontDatabase, QPixmap, QDesktopServices
from PySide6.QtWidgets import (
    QApplication, QWidget, QMainWindow, QLabel, QLineEdit, QPushButton,
    QPlainTextEdit, QTabWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QCheckBox,
    QFileDialog, QMessageBox, QProgressBar, QComboBox, QScrollArea
)
from para import __version__
from para.gui import execute, format_result
from para.gui_i18n import FORCE_LABEL, FORCE_WARNING, tr, report_value

ICON = Path(__file__).parent / "assets" / "paraencoder.svg"
APP_ID = "Laitei.ParaEncoder"
FULL_HELP = "https://laitei.dev/paraencoder"
# Official source pages only. Buttons open these externally, on click.
FONT_SOURCES = {
    "Myanmar Para Mono": "https://laitei.dev/font-specimen#download",
    "Noto Sans Myanmar": "https://fonts.google.com/noto/specimen/Noto+Sans+Myanmar",
    "Pyidaungsu": "https://mcf.org.mm/pyidaungsu-font",
}

def icon_path(platform=None):
    """Use the Windows multi-resolution ICO for the taskbar, SVG elsewhere."""
    platform = sys.platform if platform is None else platform
    path = ICON.with_suffix(".ico") if platform == "win32" else ICON
    return path if path.is_file() else ICON

def set_windows_app_id(platform=None, shell32=None):
    """Best-effort taskbar identity; must run before QApplication creation."""
    if (sys.platform if platform is None else platform) != "win32":
        return False
    try:
        if shell32 is None:
            import ctypes
            shell32 = ctypes.windll.shell32
            fn = shell32.SetCurrentProcessExplicitAppUserModelID
            fn.argtypes = [ctypes.c_wchar_p]
            fn.restype = ctypes.c_long
        return shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID) == 0
    except (AttributeError, OSError, TypeError):
        return False

def application_font_families(app):
    """Register packaged, unchanged OFL assets only in this application's Qt database."""
    from para.bundled_fonts import font_assets
    cached = getattr(app, "_para_registered_font_families", None)
    if cached is not None:
        return cached
    registered = {}
    for name, path in font_assets().items():
        try:
            font_id = QFontDatabase.addApplicationFont(str(path))
            if font_id >= 0:
                registered[name] = QFontDatabase.applicationFontFamilies(font_id)
        except (OSError, RuntimeError, ValueError):
            continue
    # Register the official matching Bold face locally for the brand title.
    # Do not treat it as a separate output family or OS-installed font.
    regular = font_assets().get("Myanmar Para Mono")
    if regular is not None:
        bold_path = regular.with_name("MyanmarParaMono-Bold.ttf")
        try:
            if bold_path.is_file():
                QFontDatabase.addApplicationFont(str(bold_path))
        except (OSError, RuntimeError, ValueError):
            pass
    app._para_registered_font_families = registered
    return registered

DEFAULT_INTERFACE_FONT = "Myanmar Para Mono"
INTERFACE_FONT_CHOICES = ("Myanmar Para Mono","Pyidaungsu","Noto Sans Myanmar","Myanmar Text")

def interface_font_options(registered):
    """Available UI faces, tracked separately from the Office output setting."""
    from para.fonts import discover_fonts
    available={name.casefold():name for name in QFontDatabase.families()}
    # The OS inventory cannot confuse Qt's application-local registration with
    # a system font. Myanmar Text is never included in application_font_families.
    installed={name.casefold() for name in discover_fonts().families}
    options={}
    for name in INTERFACE_FONT_CHOICES:
        key=name.casefold()
        bundled=next((family for family in registered.get(name,()) if family.casefold() in available),None)
        system=available.get(key) if key in installed else None
        if name=="Myanmar Text":
            bundled=None
        actual=bundled or system
        state=("Installed and bundled" if bundled and system else "Bundled (app-local)" if bundled
               else "Installed" if system else "Not installed")
        options[name]=(actual,state)
    return options

def interface_font(base, registered, selected=DEFAULT_INTERFACE_FONT):
    """Use the selected app/UI family, with explicit Myanmar and OS fallback.

    A fallback family only affects glyph rendering; no system fonts are
    installed and no Office document font preference is changed.
    """
    font = QFont(base)
    preferred = []
    available={name.casefold():name for name in QFontDatabase.families()}
    if selected in INTERFACE_FONT_CHOICES:
        preferred.extend(registered.get(selected, ()))
        if selected.casefold() in available:
            preferred.append(available[selected.casefold()])
    for name in (DEFAULT_INTERFACE_FONT, "Noto Sans Myanmar", "Pyidaungsu"):
        preferred.extend(registered.get(name, ()))
    preferred.extend(available[n.casefold()] for n in ("Noto Sans Myanmar", "Pyidaungsu", "Myanmar Text", "Myanmar Sangam MN") if n.casefold() in available)
    preferred.extend(base.families() or [base.family()])
    families = list(dict.fromkeys(n for n in preferred if n))
    if families:
        font.setFamilies(families)
    return font
STYLE = """
QWidget {background:#101822;color:#e7edf4;font-size:14px}
QMainWindow {background:#101822}
QLabel#hero {font-size:32px;font-weight:bold;color:#f0f7fc}
QLabel#subtitle {color:#a9bacb;font-size:14px}
QLabel#privacy {color:#bfe8ec;background:#183039;border:1px solid #35707e;border-radius:9px;padding:10px}
QLabel#forceWarning {color:#ffdba4;background:#362b20;border:1px solid #bd8e49;border-radius:8px;padding:9px}
QLabel#section {font-weight:bold;color:#96e7e4;font-size:16px}
QLabel#status {color:#aacbd2;font-weight:600}
QLineEdit,QPlainTextEdit,QComboBox {background:#172432;border:1px solid #35485b;border-radius:7px;padding:8px;selection-background-color:#2c7185}
QPushButton {background:#263b4c;border:1px solid #3b5164;border-radius:7px;padding:9px 14px;font-weight:600}
QPushButton:hover {background:#355065}
QPushButton#primary {background:#087e87;border:1px solid #22b9bd;color:white}
QPushButton:disabled {color:#87939c;background:#1b2631}
QPushButton#primary:disabled {color:#87939c;background:#1b2631;border:1px solid #35485b}
QTabWidget::pane {border:1px solid #35485b;border-radius:8px}
QTabBar::tab {background:#1d2b39;padding:11px 13px;border-radius:5px}
QTabBar::tab:selected {background:#087e87;color:white}
QProgressBar {border:1px solid #385064;border-radius:5px;text-align:center;min-height:18px}
QProgressBar::chunk {background:#16a6ac}
QScrollArea {border:none}
"""

class Worker(QThread):
    progress = Signal(int, object, str)
    succeeded = Signal(object)
    failed = Signal(str)
    def __init__(self, op, values, parent=None):
        super().__init__(parent); self.op=op; self.values=values
    @Slot()
    def run(self):
        try: self.succeeded.emit(execute(self.op,self.values,self.progress.emit))
        except Exception as e: self.failed.emit(f"{type(e).__name__}: {e}")

class Window(QMainWindow):
    def __init__(self, settings=None):
        super().__init__()
        self.settings = settings if settings is not None else QSettings("ParaEncoder", "Desktop")
        self.language = self.settings.value("language", "en")
        if self.language not in ("en", "my"): self.language="en"
        self._labels=[]
        self._tabs=[]
        self._reports={}
        self._status=("Ready — choose an input to begin.", {})
        self._progress_label=None
        self._detected=None
        self._dependency_inventory={}
        app=QApplication.instance()
        self._registered_fonts=application_font_families(app)
        if not hasattr(app,"_para_base_ui_font"):
            app._para_base_ui_font=QFont(app.font())
        self._base_ui_font=QFont(app._para_base_ui_font)
        requested=self.settings.value("interface_font",DEFAULT_INTERFACE_FONT,type=str)
        self._interface_options=interface_font_options(self._registered_fonts)
        self._selected_interface_font=self._resolve_interface_font(requested)
        self._interface_font_fallback=requested!=self._selected_interface_font
        self._apply_interface_font(self._selected_interface_font)
        self.setWindowIcon(QIcon(str(icon_path())))
        self.resize(1060,800); self.setMinimumSize(780,600)
        self.worker=None; self.thread=None; self.operation=None
        root=QWidget(); self.setCentralWidget(root); layout=QVBoxLayout(root)
        layout.setContentsMargins(22,18,22,18); layout.setSpacing(10)
        top=QHBoxLayout()
        titles=QVBoxLayout();titles.setSpacing(3)
        brand=QHBoxLayout();brand.setSpacing(12)
        self.brand_icon=QLabel();self.brand_icon.setObjectName("brandIcon")
        # QIcon uses the same square logical size at any display scale.
        logo_size=QSize(64,64)
        self.brand_icon.setPixmap(QIcon(str(ICON)).pixmap(logo_size,self.devicePixelRatioF()))
        self.brand_icon.setFixedSize(logo_size)
        self.brand_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand.addWidget(self.brand_icon,0,Qt.AlignmentFlag.AlignVCenter)
        self.brand_heading=QLabel("ParaEncoder");self.brand_heading.setObjectName("hero")
        brand_font=interface_font(self._base_ui_font,self._registered_fonts,DEFAULT_INTERFACE_FONT)
        brand_font.setPixelSize(32);brand_font.setWeight(QFont.Weight.Bold)
        if "Bold" in QFontDatabase.styles("Myanmar Para Mono"):
            brand_font.setStyleName("Bold")
        self.brand_heading.setFont(brand_font)
        self.brand_heading.setAlignment(Qt.AlignmentFlag.AlignVCenter|Qt.AlignmentFlag.AlignLeft)
        brand.addWidget(self.brand_heading,0,Qt.AlignmentFlag.AlignVCenter);brand.addStretch()
        titles.addLayout(brand)
        subtitle=self.label("Private, offline Zawgyi → Unicode converter  |  Version {version}",wrap=True,values={"version":__version__})
        subtitle.setObjectName("subtitle");titles.addWidget(subtitle);top.addLayout(titles,1);top.addSpacing(10)
        self.language_label=self.label("Language");top.addWidget(self.language_label)
        self.language_combo=QComboBox();self.language_combo.addItem("English","en");self.language_combo.addItem("မြန်မာ","my")
        top.addWidget(self.language_combo);layout.addLayout(top)
        privacy=self.label("PRIVACY NOTICE  •  Processing takes place on this computer. No file uploads or conversion telemetry. Review ambiguous Myanmar-script text manually.",wrap=True)
        privacy.setObjectName("privacy"); layout.addWidget(privacy)
        self.tabs=QTabWidget();self.tabs.setUsesScrollButtons(True);layout.addWidget(self.tabs,1)
        self.build_text(); self.build_files(); self.build_batch(); self.build_help(); self.build_about(); self.build_settings()
        self.status=QLabel();self.status.setObjectName("status");self.status.setWordWrap(True);layout.addWidget(self.status)
        self.progress=QProgressBar(); self.progress.setRange(0,1);self.progress.setValue(0);layout.addWidget(self.progress)
        self.language_combo.currentIndexChanged.connect(self._language_changed)
        self.settings_language.currentIndexChanged.connect(self._settings_language_changed)
        self.set_language(self.language, persist=False)
    def t(self,key,**values):
        return tr(key,self.language,**values)
    def bind(self,setter,key,**values):
        self._labels.append((setter,key,values));setter(self.t(key,**values))
    def label(self,text,wrap=False,values=None):
        widget=QLabel();widget.setTextFormat(Qt.TextFormat.PlainText)
        self.bind(widget.setText,text,**(values or {})); widget.setWordWrap(wrap);return widget
    def placeholder(self,widget,text):
        self.bind(widget.setPlaceholderText,text);return widget
    def section(self,text):
        label=self.label(text,wrap=True);label.setObjectName("section");return label
    def tab(self,title):
        scroll=QScrollArea();scroll.setWidgetResizable(True)
        tab=QWidget(); lay=QVBoxLayout(tab); lay.setContentsMargins(14,14,14,14);lay.setSpacing(10)
        scroll.setWidget(tab)
        idx=self.tabs.addTab(scroll,self.t(title));self._tabs.append((idx,title));return lay
    def button(self,text,callback,primary=False):
        b=QPushButton();self.bind(b.setText,text);b.clicked.connect(callback)
        if primary:b.setObjectName("primary")
        return b
    def checkbox(self,text):
        box=QCheckBox();self.bind(box.setText,text);return box
    def file_row(self,field,button):
        row=QHBoxLayout();row.addWidget(field,1);row.addWidget(button);return row
    def _language_changed(self):
        self.set_language(self.language_combo.currentData())
    def _settings_language_changed(self):
        self.set_language(self.settings_language.currentData())
    def set_language(self, language, *, persist=True):
        if language not in ("en","my"):return
        self.language=language
        if persist:self.settings.setValue("language",language)
        # Keep the selected interface family unchanged across languages.
        self.setFont(self._ui_font)
        self.setWindowTitle(self.t("ParaEncoder · Local Zawgyi → Unicode"))
        for combo in (self.language_combo,self.settings_language):
            old=combo.blockSignals(True);combo.setCurrentIndex(combo.findData(language));combo.blockSignals(old)
        for setter,key,values in self._labels:setter(self.t(key,**values))
        for idx,title in self._tabs:self.tabs.setTabText(idx,self.t(title))
        self.settings_font.setItemText(0,self.t("Automatic (prefer installed Pyidaungsu)"))
        for idx,(family,state) in self._font_option_labels.items():
            self.settings_font.setItemText(idx,family+" · "+self.t(state))
        self._render_interface_font_options()
        self._render_text_status();self._render_status();self._render_dependencies();self._render_links()
        for field,result in self._reports.items():field.setPlainText(format_result(result,self.language))
    def _set_status(self,key,**values):
        self._status=(key,values);self._progress_label=None;self._render_status()
    def _render_status(self):
        if self._progress_label:
            done,total,label=self._progress_label
            self.status.setText(self.t(label) if total is None else f"{self.t(label)} — {done}/{total}")
        else:
            key,values=self._status; values={**values}
            if key=="Could not finish — {message}":values["message"]=self.t(values["message"])
            self.status.setText(self.t(key,**values))
    def _text_classification(self,text):
        """Do not infer that a script run is Zawgyi unless the detector says so."""
        from para.detect import MYANMAR_RUN,detect_run
        labels={detect_run(match.group()) for match in MYANMAR_RUN.finditer(text)}
        if not labels:return "none"
        if len(labels)>1:return "mixed"
        return next(iter(labels))

    def _classification_label(self,classification):
        return self.t({"none":"No Myanmar script","unicode":"Unicode","zawgyi":"Zawgyi","mixed":"Mixed / conflicting encoding","unknown":"Uncertain"}.get(classification,classification))

    def _render_text_status(self):
        parts=[self.t("Force selected" if self.text_force.isChecked() else "Automatic detection")]
        if self.text_auto_convert.isChecked():
            parts.append(self.t("Auto convert on"))
        if self._text_live_message:
            parts.append(self.t(self._text_live_message))
        if self._detected is not None:
            parts.append(self.t("Detected: {encoding}",encoding=self._classification_label(self._detected)))
        # Keep an explicit unchanged-Unicode result green in either language.
        # A detector classification alone is never enough for green, especially
        # after a confirmed Force operation on text that may already be Unicode.
        message=self._text_live_message
        if message in ("Operation failed","Auto conversion failed. Try Convert to Unicode manually."):
            tone="#ffadb0"  # error
        elif message=="Already appears to be Unicode; text unchanged." and self._detected=="unicode":
            tone="#8ce7b0"  # reassuring, with the existing qualified wording
        elif self._detected in ("mixed","unknown") or message=="Force conversion cancelled." or self.text_force.isChecked():
            tone="#ffdba4"  # caution; Force remains explicitly risky
        else:
            tone="#aacbd2"  # neutral information
        self.text_status.setText("  |  ".join(parts))
        self.text_status.setStyleSheet(f"color:{tone};font-weight:600")
        self.convert_text_button.setEnabled(not (
            self.text_auto_convert.isChecked() and self._detected in ("unicode","none")))

    def _unchanged_text(self,text,classification,*,manual=False):
        """Display an exact unchanged copy, explicitly not a conversion result."""
        self.output_text.setPlainText(text);self._detected=classification
        if classification=="none":
            self._text_live_message="No Myanmar script detected; text unchanged."
        elif classification=="unicode":
            self._text_live_message="Already appears to be Unicode; text unchanged."
        elif self.text_force.isChecked():
            self._text_live_message="Mixed or uncertain text left unchanged. Use manual Convert to confirm Force if you are sure."
        else:
            self._text_live_message="Mixed or uncertain text left unchanged for safety."
        self._render_text_status()
        if manual:
            self._set_status("Text unchanged.");self.progress.setRange(0,1);self.progress.setValue(1)
    def force_warning(self,box):
        box.setChecked(True)
        label=self.label(FORCE_WARNING,wrap=True);label.setObjectName("forceWarning")
        box.setToolTip(self.t(FORCE_WARNING));self.bind(box.setToolTip,FORCE_WARNING)
        return label
    # A bounded local auto-conversion path avoids a worker for each keystroke.
    # Long input remains available through the existing manual QThread path.
    LIVE_TEXT_LIMIT = 10_000
    LIVE_DELAY_MS = 300

    def build_text(self):
        lay=self.tab("Text")
        self.text_force=self.checkbox(FORCE_LABEL);lay.addWidget(self.text_force);lay.addWidget(self.force_warning(self.text_force))
        self.text_auto_convert=self.checkbox("Auto convert pasted or typed text")
        self.text_auto_convert.setChecked(self.settings.value("text_auto_convert",False,type=bool))
        lay.addWidget(self.text_auto_convert)
        self.text_status=QLabel();self.text_status.setWordWrap(True);lay.addWidget(self.text_status)
        self.bind(self.text_auto_convert.setToolTip,"Auto convert updates the result locally as you paste or type. It uses the selected Force mode. For long text, use Convert to Unicode.")
        panels=QHBoxLayout();left=QVBoxLayout();right=QVBoxLayout()
        left.addWidget(self.section("Paste Myanmar text"))
        self.source_text=self.placeholder(QPlainTextEdit(),"Paste text here…");self.source_text.setMinimumHeight(110);left.addWidget(self.source_text,1)
        right.addWidget(self.section("Converted Unicode"))
        self.output_text=QPlainTextEdit();self.output_text.setReadOnly(True);self.placeholder(self.output_text,"Converted Unicode appears here")
        self.output_text.setMinimumHeight(110);right.addWidget(self.output_text,1)
        panels.addLayout(left,1);panels.addLayout(right,1);lay.addLayout(panels,1)
        row=QHBoxLayout();self.convert_text_button=self.button("Convert to Unicode",self.convert_text,True)
        row.addWidget(self.convert_text_button);row.addWidget(self.button("Clear",self.clear_text));row.addStretch()
        row.addWidget(self.button("Copy result",lambda:QApplication.clipboard().setText(self.output_text.toPlainText())));lay.addLayout(row)
        self._text_revision=0;self._text_manual_revision=None;self._text_manual_classification=None;self._text_live_message=None
        self._live_pending=False
        self._live_timer=QTimer(self);self._live_timer.setSingleShot(True);self._live_timer.setInterval(self.LIVE_DELAY_MS)
        self._live_timer.timeout.connect(self._run_live_text)
        self.source_text.textChanged.connect(self._text_input_changed)
        self.text_force.toggled.connect(self._text_input_changed)
        self.text_auto_convert.toggled.connect(self._toggle_live_text)

    def _text_input_changed(self,*_):
        # Source and Force are both part of the conversion's revision.
        self._text_revision+=1
        self._detected=None;self.output_text.clear()
        self._schedule_live_text()

    def _toggle_live_text(self,checked):
        self.settings.setValue("text_auto_convert",checked)
        self._schedule_live_text()

    def _schedule_live_text(self):
        self._live_timer.stop()
        self._live_pending=False;self._text_live_message=None
        if not self.text_auto_convert.isChecked() or self.source_text.document().isEmpty():
            self._render_text_status();return
        # QTextDocument.characterCount() avoids copying a potentially large
        # text buffer merely to check the limit. It includes the final paragraph
        # marker and uses UTF-16 units, making this a conservative upper bound.
        if self.source_text.document().characterCount()-1>self.LIVE_TEXT_LIMIT:
            self._text_live_message="Long text: use Convert to Unicode manually."
            self._render_text_status();return
        self._live_pending=True;self._text_live_message="Auto converting after a short pause…"
        if self.thread is None:self._live_timer.start()
        self._render_text_status()

    def _run_live_text(self):
        if not self._live_pending or not self.text_auto_convert.isChecked():return
        if self.thread is not None:return  # finish() reschedules current revision
        self._live_pending=False
        if self.source_text.document().isEmpty():
            self._text_live_message=None;self._render_text_status();return
        if self.source_text.document().characterCount()-1>self.LIVE_TEXT_LIMIT:
            self._text_live_message="Long text: use Convert to Unicode manually."
            self._render_text_status();return
        revision=self._text_revision
        values={"text":self.source_text.toPlainText(),"force":self.text_force.isChecked()}
        classification=self._text_classification(values["text"])
        if classification!="zawgyi":
            # Live mode never prompts or force-converts Unicode/mixed/uncertain text.
            self._unchanged_text(values["text"],classification);return
        try:
            # No networking, clipboard polling or file I/O. This synchronous
            # bounded conversion cannot race another GUI event in this callback.
            result=execute("text",values)
        except Exception:
            self._text_live_message="Auto conversion failed. Try Convert to Unicode manually."
            self._render_text_status();return
        if revision!=self._text_revision or not self.text_auto_convert.isChecked():return
        self.output_text.setPlainText(result["text"]);self._detected=classification
        self._text_live_message=None;self._render_text_status()

    def clear_text(self):
        self.source_text.clear()
        self._text_input_changed()  # also invalidate an in-flight manual result if already empty

    def convert_text(self):
        if self.thread is not None:return
        self._live_timer.stop();self._live_pending=False;self._text_live_message=None
        text=self.source_text.toPlainText()
        if not text:
            self._text_live_message="No text to convert.";self._render_text_status();return
        force=self.text_force.isChecked()
        classification=self._text_classification(text)
        if (classification=="none" or
                (classification=="unicode" and self.text_auto_convert.isChecked()) or
                (not force and classification!="zawgyi")):
            self._unchanged_text(text,classification,manual=True);return
        revision=self._text_revision
        if force and classification!="zawgyi":
            message=self.t("Detected: {encoding}",encoding=self._classification_label(classification))+"\n\n"+self.t("Force may corrupt valid Unicode or ethnic-language text. Continue only if you are sure all Myanmar-script text is Zawgyi.")
            if not self.dialog("Confirm Force conversion",message,question=True,cancel=True):
                # Cancel is non-destructive: neither text widget is touched.
                self._text_live_message="Force conversion cancelled.";self._render_text_status();return
            if revision!=self._text_revision:
                # A nested dialog can process GUI events; never convert an older revision.
                self._schedule_live_text();return
        self._text_manual_revision=revision;self._text_manual_classification=classification
        self._text_live_message=None;self._render_text_status()
        self.start("text",{"text":text,"force":force})

    def build_files(self):
        lay=self.tab("Files");form=QFormLayout(); form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        self.file_source=self.placeholder(QLineEdit(),"Choose TXT, DOCX, XLSX, PPTX, ODT, etc.")
        self.file_target=self.placeholder(QLineEdit(),"Separate output file")
        form.addRow(self.label("Input"),self.file_row(self.file_source,self.button("Browse…",self.pick_file)))
        form.addRow(self.label("Output"),self.file_row(self.file_target,self.button("Save as…",self.pick_target)))
        self.office_font=self.placeholder(QLineEdit(),"Automatic safe Myanmar font (optional)");form.addRow(self.label("Office font"),self.office_font)
        self.force=self.checkbox(FORCE_LABEL);lay.addLayout(form);lay.addWidget(self.force);lay.addWidget(self.force_warning(self.force))
        row=QHBoxLayout()
        for name,op in [("Preview","preview"),("Verify","verify"),("Quality","quality"),("Review","review"),("Convert","convert")]:
            row.addWidget(self.button(name,lambda checked=False,operation=op:self.do_file(operation),op=="convert"))
        lay.addLayout(row);self.file_report=QPlainTextEdit();self.file_report.setReadOnly(True)
        self.placeholder(self.file_report,"Results and review findings appear here.");self.file_report.setMinimumHeight(120);lay.addWidget(self.file_report,1)
    def choose_path(self,title,mode,initial=""):
        dialog=QFileDialog(self,self.t(title),initial)
        dialog.setOption(QFileDialog.Option.DontUseNativeDialog,True)
        dialog.setFileMode(mode)
        save=mode==QFileDialog.FileMode.AnyFile
        if save:dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptSave);dialog.setOption(QFileDialog.Option.DontConfirmOverwrite,True)
        if mode==QFileDialog.FileMode.Directory:dialog.setOption(QFileDialog.Option.ShowDirsOnly,True)
        for key,label in ((QFileDialog.DialogLabel.LookIn,"Look in:"),(QFileDialog.DialogLabel.FileName,"File name:"),(QFileDialog.DialogLabel.FileType,"Files of type:"),(QFileDialog.DialogLabel.Accept,"Save" if save else "Choose" if mode==QFileDialog.FileMode.Directory else "Open"),(QFileDialog.DialogLabel.Reject,"Cancel")):
            dialog.setLabelText(key,self.t(label))
        if dialog.exec():return dialog.selectedFiles()[0]
        return ""
    def pick_file(self):
        path=self.choose_path("Select file",QFileDialog.FileMode.ExistingFile)
        if path:
            p=Path(path);self.file_source.setText(path);self.file_target.setText(str(p.with_name(p.stem+"-unicode"+p.suffix)))
    def pick_target(self):
        path=self.choose_path("Choose output",QFileDialog.FileMode.AnyFile,self.file_target.text())
        if path:self.file_target.setText(path)
    def dialog(self,title,message,*,question=False,information=False,cancel=False):
        box=QMessageBox(self);box.setWindowTitle(self.t(title));box.setTextFormat(Qt.TextFormat.PlainText)
        box.setText(message)
        if question:
            box.setIcon(QMessageBox.Icon.Question)
            negative=QMessageBox.StandardButton.Cancel if cancel else QMessageBox.StandardButton.No
            box.setStandardButtons(QMessageBox.StandardButton.Yes|negative)
            box.setDefaultButton(negative);box.setEscapeButton(negative)
            box.button(QMessageBox.StandardButton.Yes).setText(self.t("Convert anyway" if cancel else "Yes"))
            box.button(negative).setText(self.t("Cancel" if cancel else "No"))
            return box.exec()==QMessageBox.StandardButton.Yes
        box.setIcon(QMessageBox.Icon.Information if information else QMessageBox.Icon.Warning)
        box.setStandardButtons(QMessageBox.StandardButton.Ok);box.button(QMessageBox.StandardButton.Ok).setText(self.t("OK"));box.exec();return False
    def do_file(self,op):
        from para.io import output_file_path,check_output_path
        source=self.file_source.text().strip();target=self.file_target.text().strip()
        values={"source":source,"target":target,"force":self.force.isChecked(),"font":self.office_font.text().strip()}
        if op=="convert":
            if not source or not target:self.dialog("Choose paths",self.t("Select an input and a separate output file."));return
            try:
                if Path(source).suffix.lower() not in {"", ".txt",".text",".log",".md",".rst",".asc",".docx",".xlsx",".xlsm",".odt",".pptx",".rtf"}:
                    if not self.dialog("Raw structured text",self.t("Structured or source files may contain keys and program code. Preview carefully. Continue with raw text conversion?"),question=True):return
                result=output_file_path(source,target);check_output_path(Path(source),result,overwrite=True)
                if result.exists():
                    if not self.dialog("Replace output?",self.t("Replace existing output file?\n{path}",path=result),question=True):return
                    values["overwrite"]=True
                values["target"]=str(result)
            except (OSError,ValueError) as e:self.dialog("Invalid output",self.t(str(e)));return
        self.start(op,values)
    def build_batch(self):
        lay=self.tab("Folder batch");form=QFormLayout();form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        self.batch_source=QLineEdit();self.batch_target=QLineEdit()
        form.addRow(self.label("Input folder"),self.file_row(self.batch_source,self.button("Browse…",lambda:self.pick_dir(self.batch_source))))
        form.addRow(self.label("Separate output folder"),self.file_row(self.batch_target,self.button("Browse…",lambda:self.pick_dir(self.batch_target))))
        self.recursive=self.checkbox("Include subfolders");form.addRow("",self.recursive);lay.addLayout(form)
        row=QHBoxLayout();row.addWidget(self.button("Preview batch",lambda:self.do_batch(True)));row.addWidget(self.button("Convert folder",lambda:self.do_batch(False),True));lay.addLayout(row)
        lay.addWidget(self.label("Original files remain unchanged. Existing output files are skipped.",wrap=True))
        lay.addWidget(self.label("Batch always uses automatic detection. Review uncertain text manually.",wrap=True))
        self.batch_report=QPlainTextEdit();self.batch_report.setReadOnly(True);lay.addWidget(self.batch_report,1)
    def pick_dir(self,field):
        path=self.choose_path("Select folder",QFileDialog.FileMode.Directory)
        if path:field.setText(path)
    def do_batch(self,dry):
        self.start("batch",{"source":self.batch_source.text().strip(),"target":self.batch_target.text().strip(),"recursive":self.recursive.isChecked(),"dry_run":dry})
    def build_help(self):
        lay=self.tab("Help")
        for line in ["1. Paste text or choose a file/folder.", "2. Preview or verify before converting.", "3. Choose a separate output and click Convert.", "4. Review quality findings, especially ambiguous Myanmar-script text.", FORCE_WARNING, "Batch always uses automatic detection. Review uncertain text manually.", "Office documents require the optional office dependencies.", "Command-line modes remain available: para (guided), para convert (direct)."]:
            lay.addWidget(self.label(line,wrap=True))
        lay.addWidget(self.section("Quick CLI examples"))
        examples=QPlainTextEdit("para\npara convert --input old.docx --output new.docx\npara preview --input old.docx\npara quality --input new.docx\npara review --input new.docx")
        examples.setReadOnly(True);examples.setMaximumHeight(130);lay.addWidget(examples)
        self.full_help_button=self.button("Full Help (website)",self.open_full_help,True)
        lay.addWidget(self.full_help_button)
        lay.addWidget(self.label("This opens the official help website in your browser. No document content is sent.",wrap=True))
        lay.addWidget(self.button("Terms of Use & Privacy Policy",self.review_policy))
        lay.addStretch()
    def review_policy(self):
        from para.gui_policy import show_policy_review
        show_policy_review(self,self.language)
    def open_full_help(self):
        QDesktopServices.openUrl(QUrl(FULL_HELP+"?lang="+self.language))
    def build_about(self):
        from para.branding import WEBSITE,REPOSITORY,README,DOCUMENTATION,API_DOCS,ISSUES,SUPPORT
        lay=self.tab("About")
        profile=QHBoxLayout()
        portrait=QLabel()
        from para.gui_portrait import PORTRAIT_JPEG
        picture=QPixmap()
        if picture.loadFromData(PORTRAIT_JPEG,"JPEG"):
            portrait.setPixmap(picture.scaled(116,116,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
            profile.addWidget(portrait)
        profile_text=QVBoxLayout()
        profile_text.addWidget(self.section("Developer: Laitei"))
        profile_text.addWidget(self.label("Independent software developer and BCA graduate. Focused on Mara language preservation and free tools, including Haolei, Mara Typing Practice and ParaEncoder.",wrap=True))
        profile_text.addWidget(self.label("Version {version} · MIT License",values={"version":__version__}))
        profile.addLayout(profile_text,1);lay.addLayout(profile)

        lay.addWidget(self.section("Developer social profiles"))
        social=QHBoxLayout();self.social_buttons={}
        for name,profile_url in (
            ("GitHub","https://github.com/laiteichozah"),
            ("Bluesky","https://bsky.app/profile/laitei.dev"),
            ("Facebook","https://www.facebook.com/laitei.fb"),
            ("YouTube","https://www.youtube.com/@haoleimrh"),
            ("Reddit","https://www.reddit.com/user/Laitei"),
            ("Instagram","https://www.instagram.com/laiteimrh/"),
        ):
            btn=QPushButton();btn.setObjectName("social-"+name.lower())
            btn.setIcon(QIcon(str(ICON.parent/("social-"+name.lower()+".svg"))));btn.setIconSize(QSize(21,21))
            btn.setAccessibleName(name);btn.setToolTip(name+" · "+profile_url)
            btn.setProperty("profile_url",profile_url)
            btn.clicked.connect(lambda checked=False,url=profile_url:QDesktopServices.openUrl(QUrl(url)))
            self.social_buttons[name]=btn;social.addWidget(btn)
        social.addStretch();lay.addLayout(social)
        lay.addWidget(self.section("Resources"))
        self._links=[]
        for title,url in (("Website",WEBSITE),("About the developer","https://laitei.dev/about"),("GitHub repository",REPOSITORY),("README",README),("Documentation",DOCUMENTATION),("Local REST API",API_DOCS),("Report a bug",ISSUES),("Support (optional)",SUPPORT)):
            lab=QLabel();lab.setTextFormat(Qt.TextFormat.RichText);lab.setOpenExternalLinks(True);lab.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
            lab.setWordWrap(True);self._links.append((lab,title,url));lay.addWidget(lab)
        lay.addWidget(self.label("External links open in your browser only when clicked. The website has its own privacy policy.",wrap=True))
        lay.addWidget(self.section("Privacy policy"))
        for line in ("Sensitive documents stay on this device. ParaEncoder sends no conversion telemetry and does not upload source files. Use separate output paths and review uncertain text.","History is off by default. If you enable it, only local filenames, timestamps and quality status are stored — never document contents."):
            lay.addWidget(self.label(line,wrap=True))
        lay.addWidget(self.button("Terms of Use & Privacy Policy",self.review_policy))
        lay.addWidget(self.section("Bundled fonts and licenses"))
        lay.addWidget(self.label("Myanmar Para Mono, Noto Sans Myanmar and Pyidaungsu are bundled unchanged under the SIL Open Font License 1.1. Their copyright and license notices are included in this package. They are loaded only by ParaEncoder, never installed into your operating system.",wrap=True))
        lay.addWidget(self.section("Local dependencies"))
        self.dependency_view=QPlainTextEdit();self.dependency_view.setReadOnly(True);self.dependency_view.setMinimumHeight(140);lay.addWidget(self.dependency_view)
        lay.addWidget(self.button("Refresh dependency status",self.refresh_dependencies))
        lay.addWidget(self.label("Optional packages are needed only for their feature. This inventory is not a compatibility test.",wrap=True))
        self.refresh_dependencies()
        lay.addStretch()
    def _render_links(self):
        for label,title,url in self._links:
            label.setText(f'<a style="color:#96e7e4" href="{html.escape(url,quote=True)}">{html.escape(self.t(title))}</a>')
    def refresh_dependencies(self):
        from para.dependencies import inventory,GROUPS
        from importlib.metadata import version,PackageNotFoundError
        self._dependency_inventory={GROUPS[key][0]:values for key,values in inventory().items()}
        try:qt=version("PySide6-Essentials")
        except PackageNotFoundError:qt=None
        self._dependency_inventory["GUI (Qt)"]={"PySide6-Essentials":qt}
        self._render_dependencies()
    def _render_dependencies(self):
        lines=[]
        for group,packages in self._dependency_inventory.items():
            lines.append(self.t(group))
            for name,v in packages.items():lines.append("  "+("✓ " if v else "○ ")+name+" · "+(v or self.t("Not installed")))
        self.dependency_view.setPlainText("\n".join(lines))
    def _resolve_interface_font(self, requested):
        if requested in self._interface_options and self._interface_options[requested][0]:
            return requested
        return next((name for name in (DEFAULT_INTERFACE_FONT,"Noto Sans Myanmar","Pyidaungsu","Myanmar Text")
                     if self._interface_options.get(name,(None,None))[0]),None)

    def _apply_interface_font(self, selected):
        # Changing fonts must not rewrite the text buffer or restart conversion.
        # Temporarily block plain-text signals in case Qt reports a format event.
        widgets=[getattr(self,name,None) for name in ("source_text","output_text")]
        blocked=[(widget,widget.blockSignals(True)) for widget in widgets if widget is not None]
        try:
            self._ui_font=interface_font(self._base_ui_font,self._registered_fonts,selected)
            QApplication.instance().setFont(self._ui_font)
            self.setFont(self._ui_font)
            # A polished Qt stylesheet can give existing child controls an
            # explicit old family. Update their family lists without changing
            # their existing size/weight or the separately branded heading.
            for widget in self.findChildren(QWidget):
                if widget is getattr(self,"brand_heading",None) or widget is getattr(self,"brand_icon",None):
                    continue
                font=QFont(widget.font())
                font.setFamilies(self._ui_font.families())
                font.setStyleName("")
                widget.setFont(font)
        finally:
            for widget,was_blocked in blocked:widget.blockSignals(was_blocked)

    def _populate_interface_font_options(self):
        combo=self.interface_font_combo
        blocked=combo.blockSignals(True)
        combo.clear();self._interface_option_labels={}
        for name,(actual,state) in self._interface_options.items():
            combo.addItem(name,name)
            i=combo.count()-1;self._interface_option_labels[i]=(name,state)
            if actual is None:
                item=combo.model().item(i)
                if item is not None:item.setEnabled(False)
        if self._selected_interface_font is None:
            combo.addItem(self.t("System fallback font"),None)
        combo.setCurrentIndex(combo.findData(self._selected_interface_font))
        combo.blockSignals(blocked)
        self._render_interface_font_options()

    def _render_interface_font_options(self):
        for idx,(family,state) in self._interface_option_labels.items():
            label=family+(" ("+self.t("default")+")" if family==DEFAULT_INTERFACE_FONT else "")
            self.interface_font_combo.setItemText(idx,label+" · "+self.t(state))
        if self._selected_interface_font is None:
            idx=self.interface_font_combo.findData(None)
            if idx>=0:self.interface_font_combo.setItemText(idx,self.t("System fallback font"))
        if self._interface_font_fallback:
            font=self._selected_interface_font or self.t("System fallback font")
            self.interface_font_status.setText(self.t("Saved interface font unavailable; using {font}.",font=font))
        else:
            font=self._selected_interface_font or self.t("System fallback font")
            self.interface_font_status.setText(self.t("Current interface font: {font}",font=font))

    def _interface_font_changed(self):
        selected=self.interface_font_combo.currentData()
        if selected not in self._interface_options or not self._interface_options[selected][0]:
            self._populate_interface_font_options();return
        self._selected_interface_font=selected;self._interface_font_fallback=False
        self.settings.setValue("interface_font",selected)
        self._apply_interface_font(selected)
        self._render_interface_font_options()
        self._set_status("Interface font saved: {font}",font=selected)

    def _refresh_interface_font_options(self):
        current=self._selected_interface_font
        self._interface_options=interface_font_options(self._registered_fonts)
        selected=self._resolve_interface_font(current)
        if selected!=current:
            self._selected_interface_font=selected;self._interface_font_fallback=True
            self._apply_interface_font(selected)
        self._populate_interface_font_options()

    def _populate_font_options(self, selected=None):
        from para.fonts import discover_fonts,PREFERRED_MYANMAR
        from para.bundled_fonts import FONT_FILES,font_assets
        inv=discover_fonts()
        known_names={x.casefold() for x in (*PREFERRED_MYANMAR,*FONT_FILES,"Myanmar Text")}
        families=inv.myanmar if inv.myanmar is not None else tuple(n for n in inv.families if n.casefold() in known_names)
        installed={n.casefold():n for n in (families or ())}
        packaged={n.casefold():n for n in font_assets()}
        named=list(dict.fromkeys([*FONT_FILES,"Myanmar Text",*sorted(installed.values(),key=str.casefold)]))
        blocked=self.settings_font.blockSignals(True)
        self.settings_font.clear()
        self.settings_font.addItem(self.t("Automatic (prefer installed Pyidaungsu)"),None)
        self._font_option_labels={}
        seen=set()
        for name in named:
            key=name.casefold()
            if key in seen:continue
            seen.add(key)
            family=installed.get(key,packaged.get(key,name))
            is_installed=key in installed
            is_bundled=key in packaged
            state=("Installed and bundled" if is_bundled and is_installed else "Installed" if is_installed else "Bundled (app-local)" if is_bundled else "Not installed")
            self.settings_font.addItem(family+" · "+self.t(state),family)
            idx=self.settings_font.count()-1;self._font_option_labels[idx]=(family,state)
            if not (is_installed or is_bundled):
                item=self.settings_font.model().item(idx)
                if item is not None:item.setEnabled(False)
        index=next((i for i,(name,state) in self._font_option_labels.items() if selected and name.casefold()==selected.casefold() and state!="Not installed"),0)
        self.settings_font.setCurrentIndex(index)
        self.settings_font.blockSignals(blocked)

    def refresh_font_status(self):
        from para.fonts import discover_fonts
        current=self.settings_font.currentData()
        # The OS inventory is independent of app-local Qt registrations.
        clear=getattr(discover_fonts,"cache_clear",None)
        if clear:clear()
        self._populate_font_options(current)
        self._refresh_interface_font_options()
        self._set_status("Installed font status refreshed.")

    def open_font_source(self, family):
        # The only network action is the browser launch in direct response to a click.
        url=FONT_SOURCES.get(family)
        if url and not QDesktopServices.openUrl(QUrl(url)):
            self.dialog("Could not open font",self.t("Open the official font website manually: {url}",url=url))

    def open_bundled_font(self, family):
        from para.bundled_fonts import font_assets
        path=font_assets().get(family)
        if path is None or not path.is_file():
            self.dialog("Could not open font",self.t("The bundled TTF is not available. Use the official font website."))
            return
        # Opens the default OS font viewer; ParaEncoder itself never installs fonts.
        if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.resolve()))):
            self.dialog("Could not open font",self.t("Open this font file manually: {path}",path=path))

    def build_font_links(self,lay):
        from para.bundled_fonts import font_assets
        lay.addWidget(self.section("Font downloads and manual installation"))
        lay.addWidget(self.label("The three bundled OFL fonts can be opened offline with your system font viewer. Choose Install there if you want to use them in Word or other apps. ParaEncoder never installs fonts automatically.",wrap=True))
        rows=QFormLayout()
        rows.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        self.font_source_buttons={}
        self.font_file_buttons={}
        for family,url in FONT_SOURCES.items():
            links=QHBoxLayout()
            website=self.button("Official download page",lambda checked=False,f=family:self.open_font_source(f))
            website.setProperty("font_source_url",url)
            website.setAccessibleName(family+" · "+self.t("Official download page"))
            self.bind(website.setAccessibleName,"{font} · Official download page",font=family)
            website.setToolTip(url)
            local=self.button("Open bundled TTF",lambda checked=False,f=family:self.open_bundled_font(f))
            self.bind(local.setAccessibleName,"{font} · Open bundled TTF",font=family)
            self.bind(local.setToolTip,"Open the local font viewer; install manually if desired.")
            local.setEnabled(family in font_assets())
            self.font_source_buttons[family]=website
            self.font_file_buttons[family]=local
            links.addWidget(website);links.addWidget(local);links.addStretch()
            rows.addRow(self.label(family),links)
        lay.addLayout(rows)
        lay.addWidget(self.label("Myanmar Text is a proprietary Windows font and is not included. After manual installation, refresh the list and restart Office if needed.",wrap=True))
        lay.addWidget(self.button("Refresh installed font status",self.refresh_font_status))
        lay.addWidget(self.label("Website links open in your browser only when clicked. No document contents are sent.",wrap=True))

    def build_settings(self):
        from para.fonts import saved_font
        from para import history
        lay=self.tab("Settings")
        lay.addWidget(self.section("Interface language"));self.settings_language=QComboBox();self.settings_language.addItem("English","en");self.settings_language.addItem("မြန်မာ","my");lay.addWidget(self.settings_language)
        lay.addWidget(self.section("Interface font"));self.interface_font_combo=QComboBox()
        self.interface_font_status=QLabel();self.interface_font_status.setWordWrap(True)
        self._populate_interface_font_options()
        self.interface_font_combo.currentIndexChanged.connect(self._interface_font_changed)
        lay.addWidget(self.interface_font_combo);lay.addWidget(self.interface_font_status)
        lay.addWidget(self.label("Changes the ParaEncoder interface only. The brand title and Office output font preference stay unchanged.",wrap=True))
        lay.addWidget(self.section("Default Office Unicode Myanmar font"));self.settings_font=QComboBox()
        self._populate_font_options(saved_font())
        lay.addWidget(self.settings_font)
        lay.addWidget(self.label("Automatic prefers system-installed Myanmar fonts. Bundled fonts may be selected explicitly for Office output; recipients must install the selected font separately to render the document. No system font is installed automatically.",wrap=True))
        lay.addWidget(self.label("This changes output Office documents, not source files.",wrap=True))
        lay.addWidget(self.button("Save font choice",self.save_font_choice))
        self.build_font_links(lay)
        lay.addWidget(self.section("Local history"));self.history_checkbox=self.checkbox("Enable local conversion history")
        try:self.history_checkbox.setChecked(history.enabled())
        except Exception:self.history_checkbox.setEnabled(False)
        self.history_checkbox.toggled.connect(self.toggle_history);lay.addWidget(self.history_checkbox)
        lay.addWidget(self.label("History is off by default. If you enable it, only local filenames, timestamps and quality status are stored — never document contents.",wrap=True))
        row=QHBoxLayout();row.addWidget(self.button("View recent history",self.view_history));row.addWidget(self.button("Clear history",self.clear_history));lay.addLayout(row)
        self.history_view=QPlainTextEdit();self.history_view.setReadOnly(True);self.history_view.setMinimumHeight(110);lay.addWidget(self.history_view,1)
    def save_font_choice(self):
        from para.fonts import save_font,resolve_font
        try:
            save_font(self.settings_font.currentData())
            plan=resolve_font()
            self._set_status("Font saved: {font}",font=plan.myanmar)
            if plan.warning:self.dialog("Font notice",self.t(plan.warning))
        except (OSError,ValueError) as e:self.dialog("Configuration could not be saved.",self.t(str(e)))
    def toggle_history(self,checked):
        from para import history
        try:
            if checked and not self.dialog("Enable history?",self.t("Store local filenames, timestamps and quality status on this device? Document contents are never stored."),question=True):
                self.history_checkbox.blockSignals(True);self.history_checkbox.setChecked(False);self.history_checkbox.blockSignals(False);return
            history.set_enabled(checked)
        except Exception as e:
            self.history_checkbox.blockSignals(True);self.history_checkbox.setChecked(not checked);self.history_checkbox.blockSignals(False)
            self.dialog("History unavailable",self.t(str(e)))
    def view_history(self):
        from para import history
        try:
            data=history.records()
            if data:self._reports[self.history_view]=data;self.history_view.setPlainText(format_result(data,self.language))
            else:self._reports.pop(self.history_view,None);self.bind(self.history_view.setPlaceholderText,"No history entries.");self.history_view.clear()
        except Exception as e:self.dialog("History unavailable",self.t(str(e)))
    def clear_history(self):
        from para import history
        if not self.dialog("Clear local history?",self.t("Clear stored local conversion history?"),question=True):return
        try:history.clear();self.view_history();self._set_status("History cleared.")
        except Exception as e:self.dialog("History unavailable",self.t(str(e)))
    def start(self,op,values):
        if self.thread is not None: return
        self._live_timer.stop()
        self.operation=op;self.tabs.setEnabled(False);self._set_status("Starting…")
        self.progress.setRange(0,0)
        # An operation is a single QThread; no separate QObject is destroyed
        # in the worker thread while its Python slot is still unwinding.
        self.thread=Worker(op,values,self)
        self.worker=self.thread
        self.worker.progress.connect(self.on_progress,Qt.ConnectionType.QueuedConnection)
        self.worker.succeeded.connect(self.on_success,Qt.ConnectionType.QueuedConnection)
        self.worker.failed.connect(self.on_failed,Qt.ConnectionType.QueuedConnection)
        self.thread.finished.connect(self.finish,Qt.ConnectionType.QueuedConnection)
        self.thread.start()
    @Slot(int,object,str)
    def on_progress(self,done,total,label):
        self._progress_label=(done,total,label);self._render_status()
        if total is None:self.progress.setRange(0,0)
        else:self.progress.setRange(0,max(1,total));self.progress.setValue(done if total else 1)
    @Slot(object)
    def on_success(self,result):
        if self.operation=="text":
            if self._text_manual_revision!=self._text_revision:
                self._set_status("Text changed; previous conversion discarded.")
                self.progress.setRange(0,1);self.progress.setValue(0)
                return
            self.output_text.setPlainText(result["text"]);self._detected=self._text_manual_classification;self._text_live_message=None;self._render_text_status()
        else:
            field=self.batch_report if self.operation=="batch" else self.file_report
            self._reports[field]=result;field.setPlainText(format_result(result,self.language))
        self._set_status("Finished.");self.progress.setRange(0,1);self.progress.setValue(1)
    @Slot(str)
    def on_failed(self,message):
        if self.operation=="text" and self._text_manual_revision!=self._text_revision:
            self._set_status("Text changed; previous conversion discarded.")
            self.progress.setRange(0,1);self.progress.setValue(0)
            return
        # Translate known application error messages; retain technical details verbatim.
        _,sep,detail=message.partition(": ")
        display=self.t(detail) if sep else self.t(message)
        self._set_status("Could not finish — {message}",message=detail if sep else message);self.progress.setRange(0,1);self.progress.setValue(0)
        if self.operation=="text":
            self._text_live_message="Operation failed";self._render_text_status()
        self.dialog("Operation failed",display)
    @Slot()
    def finish(self):
        thread=self.thread
        if thread is None:
            return
        # finished can be emitted before native thread-local cleanup completes.
        # Join before releasing Python wrappers or scheduling QObject deletion.
        thread.wait()
        self.thread=None;self.worker=None
        thread.deleteLater()
        self.tabs.setEnabled(True)
        if self._live_pending:self._schedule_live_text()
    def closeEvent(self,event):
        if self.thread is not None:
            self.dialog("Please wait",self.t("A local operation is still running. Wait until it finishes."),information=True);event.ignore()
        else:
            self._live_timer.stop();event.accept()

def run(settings=None):
    from para.gui_policy import confirm_startup_policy
    set_windows_app_id()
    app=QApplication.instance() or QApplication(sys.argv[:1]);app.setApplicationName("ParaEncoder")
    app.setWindowIcon(QIcon(str(icon_path())))
    if not hasattr(app,"_para_base_ui_font"):
        app._para_base_ui_font=QFont(app.font())
    app.setFont(interface_font(app._para_base_ui_font,application_font_families(app)))
    app.setStyle("Fusion");app.setStyleSheet(STYLE)
    settings=QSettings("ParaEncoder","Desktop") if settings is None else settings
    if not confirm_startup_policy(settings):
        return 0
    w=Window(settings);w.show()
    return app.exec()
