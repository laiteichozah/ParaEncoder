"""Desktop-only, versioned first-run acknowledgement and policy review.

The policy preference is local to the desktop GUI. Importing or invoking the
core converter, command-line commands, Python API, or REST API does not run it.
"""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSettings,Qt
from PySide6.QtWidgets import (
    QApplication,QCheckBox,QComboBox,QDialog,QHBoxLayout,QLabel,QMessageBox,
    QPlainTextEdit,QPushButton,QTabWidget,QVBoxLayout,
)

POLICY_VERSION="2026-12-29.1"
ACCEPTED_VERSION_KEY="gui_policy_accepted_version"

TERMS={
"en":"""TERMS OF USE

1. About ParaEncoder
ParaEncoder is a local, open-source tool for converting Burmese Zawgyi-encoded text to Unicode. The developer is Laitei. The desktop application provides text and supported-file conversion, preview, verification, quality checks, manual review and batch tools.

2. Software and font licenses
The ParaEncoder software is distributed under the MIT License; see the LICENSE included with the software for the actual copyright notice, permissions and conditions. This acknowledgement does not restrict or replace your rights under the MIT License.

Myanmar Para Mono, Noto Sans Myanmar and Pyidaungsu are included unmodified under the SIL Open Font License 1.1. Their copyright notices and licenses are included with the package. These font files are licensed separately from the MIT software. The application does not install system fonts automatically. Office documents may reference a selected font family, so the font may need to be installed separately on the device where the document is opened.

3. Safe conversion and responsibility
Detection is heuristic: it estimates likely Zawgyi or Unicode encoding, not proof of certainty. Rule-based detection and conversion cannot guarantee the accuracy, completeness, visual layout or compatibility of every document. Keep backups, use separate output paths, review the preview and verify the converted result before relying on it. Existing output replacement requires explicit confirmation in the GUI; the original document should remain unchanged.

The Force option is suitable only when you know the Myanmar-script input is entirely Zawgyi. Force can corrupt valid Unicode, mixed encodings and ethnic-language text (including Shan, Mon and Karen). Use automatic detection or manual review if uncertain. In the pasted/typed Text tab, Auto mode leaves likely Unicode, non-Myanmar, mixed or uncertain text unchanged instead of forcing conversion. Live text conversion transforms only confidently detected Zawgyi; automatic checks do not certify accuracy. Files are inspected using the supported format and conversion mode; review uncertain findings manually. Verify results, especially for confidential, legal or official documents.

4. Third-party services and content
You are responsible for having permission to process the documents you choose. Website links, optional package installation and external software follow their own terms and privacy practices. Opening a website is separate from local conversion.

5. No warranty
The software is provided as-is, without warranty, as described in the included MIT License. Use it at your own discretion; no detection or verification result certifies document accuracy. Review the Privacy Policy for what the desktop application stores locally.

The versioned acknowledgement applies to the desktop GUI only; it is not a new license for the software or its bundled fonts.""",
"my":"""အသုံးပြုမှု စည်းကမ်းချက်များ

၁။ ParaEncoder အကြောင်း
ParaEncoder သည် မြန်မာ Zawgyi ကုဒ်စနစ်ဖြင့် ရေးထားသည့် စာသားကို Unicode သို့ ပြောင်းပေးသော စက်တွင်းသုံး အခမဲ့ open-source ကိရိယာဖြစ်သည်။ ဖန်တီးသူမှာ Laitei ဖြစ်သည်။ Desktop အက်ပ်တွင် စာသားနှင့် ပံ့ပိုးထားသော ဖိုင်များ ပြောင်းခြင်း၊ ကြိုတင်ရလဒ်ကြည့်ခြင်း၊ အတည်ပြုစစ်ဆေးခြင်း၊ အရည်အသွေးစစ်ခြင်း၊ ကိုယ်တိုင်ပြန်စစ်ခြင်းနှင့် ဖိုင်တွဲလိုက် ပြောင်းခြင်းများ ပါဝင်သည်။

၂။ ဆော့ဖ်ဝဲနှင့် ဖောင့်လိုင်စင်များ
ParaEncoder ဆော့ဖ်ဝဲကို MIT License အရ ဖြန့်ချိသည်။ ဆော့ဖ်ဝဲနှင့်အတူ ပါဝင်သည့် LICENSE တွင် မူပိုင်ခွင့်၊ ခွင့်ပြုချက်များနှင့် စည်းကမ်းချက်များကို ကြည့်ပါ။ ဤအတည်ပြုချက်သည် MIT License အရ ရရှိထားသော သင့်အခွင့်အရေးများကို ကန့်သတ်ခြင်း သို့မဟုတ် အစားထိုးခြင်း မပြုပါ။

Myanmar Para Mono၊ Noto Sans Myanmar နှင့် Pyidaungsu တို့ကို SIL Open Font License 1.1 အရ မပြောင်းလဲဘဲ ထည့်သွင်းထားသည်။ သက်ဆိုင်ရာ မူပိုင်ခွင့်နှင့် လိုင်စင်စာသားများကို ဆော့ဖ်ဝဲအထုပ်တွင် ထည့်ထားသည်။ ထိုဖောင့်များသည် MIT ဆော့ဖ်ဝဲလိုင်စင်နှင့် သီးခြားလိုင်စင်ရှိသည်။ အက်ပ်သည် စက်စနစ်တွင် ဖောင့်ကို အလိုအလျောက် မတင်ပါ။ ရလဒ် Office ဖိုင်တွင် ရွေးထားသော ဖောင့်အမည်ကို ရည်ညွှန်းနိုင်သဖြင့် စာတမ်းဖွင့်မည့် စက်တွင် ထိုဖောင့်ကို သီးခြား ထည့်သွင်းရန် လိုအပ်နိုင်သည်။

၃။ ဘေးကင်းစွာ ပြောင်းခြင်းနှင့် တာဝန်ယူမှု
ကုဒ်စနစ် စစ်ဆေးခြင်းသည် ခန့်မှန်းစစ်ဆေးမှုဖြစ်သည်။ Zawgyi သို့မဟုတ် Unicode ဖြစ်နိုင်ခြေကိုသာ ခွဲခြားပေးပြီး လုံးဝသေချာကြောင်း သက်သေ မဟုတ်ပါ။ စည်းမျဉ်းအခြေပြု စစ်ဆေးခြင်းနှင့် ပြောင်းခြင်းသည် စာတမ်းအားလုံး၏ စာသားမှန်ကန်မှု၊ ပြည့်စုံမှု၊ အမြင်အပြင်အဆင်နှင့် လိုက်ဖက်မှုကို အာမမခံနိုင်ပါ။ မူရင်းဖိုင်ကို အရန်သိမ်းထားပါ၊ သီးခြားရလဒ်ဖိုင်လမ်းကြောင်း သုံးပါ၊ ကြိုတင်ရလဒ်နှင့် ပြောင်းပြီးစာတမ်းကို မသုံးမီ ပြန်လည်စစ်ဆေးပါ။ GUI တွင် ရှိပြီးသားရလဒ်ဖိုင်ကို အစားထိုးရန် သီးခြားအတည်ပြုချက် လိုသည်။ မူရင်းဖိုင်ကို မပြောင်းလဲဘဲ ထားရှိသင့်သည်။

မြန်မာအက္ခရာစာသားအားလုံး Zawgyi ဖြစ်ကြောင်း သေချာမှသာ Force ကို သုံးပါ။ Force သည် မှန်ကန်သော Unicode၊ ကုဒ်စနစ်ရောနှောနေသော စာသားနှင့် ရှမ်း၊ မွန်၊ ကရင် အပါအဝင် တိုင်းရင်းသားစာသားများကို ပျက်စီးစေနိုင်သည်။ မသေချာပါက အလိုအလျောက်စစ်ဆေးခြင်း သို့မဟုတ် ကိုယ်တိုင်ပြန်စစ်ခြင်းကို အသုံးပြုပါ။ စာသားကူးထည့်ခြင်း သို့မဟုတ် ရိုက်ထည့်ခြင်း ပြုနိုင်သော Text အပိုင်းတွင် Auto စနစ်သည် Unicode ဖြစ်နိုင်သောစာ၊ မြန်မာအက္ခရာ မပါသောစာ၊ ရောနှောနေသောစာနှင့် မသေချာသောစာကို မပြောင်းလဲဘဲ ထားသည်။ စာသား အလိုအလျောက်ပြောင်းခြင်းသည် Zawgyi ဖြစ်ကြောင်း ယုံကြည်စိတ်ချစွာ စစ်တွေ့သောစာကိုသာ ပြောင်းသည်။ အလိုအလျောက် စစ်ဆေးမှုသည် မှန်ကန်ကြောင်း အာမမခံပါ။ ဖိုင်များကို ပံ့ပိုးထားသော ဖိုင်အမျိုးအစားနှင့် ရွေးထားသည့် ပြောင်းလဲမှုစနစ်အလိုက် စစ်ဆေးပြီး မသေချာသော တွေ့ရှိချက်များကို ကိုယ်တိုင် ပြန်စစ်ပါ။ လျှို့ဝှက်စာတမ်း၊ ဥပဒေဆိုင်ရာစာတမ်းနှင့် တရားဝင်စာတမ်းတို့အတွက် အထူးသဖြင့် ရလဒ်ကို ပြန်စစ်ပါ။

၄။ ပြင်ပဝန်ဆောင်မှုများနှင့် အကြောင်းအရာ
သင်ရွေးချယ်သော စာတမ်းများကို စီမံလုပ်ဆောင်ရန် လိုအပ်သော ခွင့်ပြုချက်ရှိရန် သင့်တွင် တာဝန်ရှိသည်။ ဝက်ဘ်ဆိုက်လင့်ခ်များ၊ ရွေးချယ်ထည့်သွင်းနိုင်သော ဆော့ဖ်ဝဲအစိတ်အပိုင်းများနှင့် ပြင်ပဆော့ဖ်ဝဲများတွင် ကိုယ်ပိုင် စည်းကမ်းချက်များနှင့် ကိုယ်ရေးအချက်အလက်ဆိုင်ရာ မူဝါဒများ ရှိသည်။ ဝက်ဘ်ဆိုက်တစ်ခုကို ဖွင့်ခြင်းသည် စက်တွင်း၌ စာတမ်းပြောင်းခြင်းနှင့် သီးခြားဖြစ်သည်။

၅။ အာမခံချက်မရှိခြင်း
ပါဝင်သည့် MIT License တွင် ဖော်ပြထားသည့်အတိုင်း ဆော့ဖ်ဝဲကို ရရှိသည့်အတိုင်း အာမခံချက်မရှိဘဲ ဖြန့်ချိသည်။ သင့်ဆုံးဖြတ်ချက်ဖြင့် အသုံးပြုပါ။ စစ်ဆေးမှုတစ်စုံတစ်ရာသည် စာတမ်းတစ်ခု၏ မှန်ကန်မှုကို အတည်ပြုလက်မှတ် ထုတ်ပေးခြင်း မဟုတ်ပါ။ Desktop အက်ပ်က စက်တွင်း၌ သိမ်းဆည်းသည့် အချက်အလက်များကို ကိုယ်ရေးအချက်အလက် မူဝါဒတွင် ဖတ်ပါ။

ဗားရှင်းအလိုက် ဤအတည်ပြုချက်သည် Desktop GUI အတွက်သာ ဖြစ်ပြီး ဆော့ဖ်ဝဲ သို့မဟုတ် ပါဝင်သည့်ဖောင့်များအတွက် လိုင်စင်အသစ် မဟုတ်ပါ။""",
}

PRIVACY={
"en":"""PRIVACY POLICY

1. Scope and local processing
This policy describes the ParaEncoder desktop GUI. ParaEncoder processes source text and supported files on your device. The converter does not upload your documents, send conversion telemetry or require an account, and local conversion does not require an internet connection.

2. Your text, files and reports
ParaEncoder detects likely encodings in typed or pasted text and supported files locally on your device; this detection is heuristic rather than a guarantee. Input text and files are read only to carry out the task you select. Text typed or pasted is displayed in the local application. Clipboard access occurs only through your explicit paste or copy action; optional live text conversion operates locally and does not monitor the clipboard. Output files and reports are saved to local paths you select; ParaEncoder does not upload them. Preview may create temporary files locally for supported formats, and discards them after use. Review findings can identify locations of possible Zawgyi or uncertain script; review them carefully.

3. Optional local conversion history
History is OFF by default. If you explicitly enable it, ParaEncoder stores up to 200 local conversion metadata records, containing file basenames (not full paths), timestamps and quality status, not document contents. You can view, disable or clear this history in Settings; disabling stops new records and clearing removes saved entries. The core Python and REST APIs do not record history.

4. Local preferences and acknowledgement
The desktop application stores local settings such as interface language, selected interface/font preferences, optional live text conversion and the accepted policy version. The Office font preference and opt-in history are stored locally. Acceptance records only the policy version and selected interface language, not your typed text, documents or identity. You can revisit these policies in Help or About.

5. External links and optional software
Official website, Help, support, social links and font download links open your browser only when you click them. Those websites have their own privacy practices. Opening them does not attach your document or source text. You may choose to install optional dependencies or fonts separately; external installers, package repositories, browsers and operating systems have their own privacy practices. The bundled fonts are loaded by the app and are not installed into the operating system automatically.

6. Your device and sensitive documents
Use a trusted device, keep original backups and store your output and local history carefully. ParaEncoder cannot control other applications, operating-system services, clipboard utilities, cloud sync or access to paths you select. For confidential documents, process locally and avoid untrusted third-party services.""",
"my":"""ကိုယ်ရေးအချက်အလက် မူဝါဒ

၁။ အကျုံးဝင်မှုနှင့် စက်တွင်း စီမံလုပ်ဆောင်ခြင်း
ဤမူဝါဒသည် ParaEncoder Desktop GUI အကြောင်း ဖြစ်သည်။ ParaEncoder သည် မူရင်းစာသားနှင့် ပံ့ပိုးထားသော ဖိုင်များကို သင့်စက်ပေါ်တွင်ပင် စီမံလုပ်ဆောင်သည်။ စာတမ်းများကို အင်တာနက်သို့ တင်ပို့ခြင်း၊ အသုံးပြုမှုအချက်အလက်များ ပေးပို့ခြင်း မပြုပါ။ အကောင့်ဖွင့်ရန် မလိုဘဲ စက်တွင်းစာတမ်းပြောင်းရန် အင်တာနက်ချိတ်ဆက်မှု မလိုပါ။

၂။ သင့်စာသား၊ ဖိုင်များနှင့် စစ်ဆေးချက်များ
ရိုက်ထည့်ထားသောစာ၊ ကူးထည့်ထားသောစာနှင့် ပံ့ပိုးထားသည့်ဖိုင်များ၏ ကုဒ်စနစ်ကို ParaEncoder က သင့်စက်တွင်း၌သာ ခန့်မှန်းစစ်ဆေးသည်။ ထိုစစ်ဆေးမှုသည် အာမခံချက် မဟုတ်ပါ။ သင်ရွေးချယ်သော လုပ်ဆောင်ချက်အတွက်သာ မူရင်းစာသားနှင့် ဖိုင်ကို ဖတ်သည်။ ရိုက်ထည့်ထားသော သို့မဟုတ် ကူးထည့်ထားသော စာသားကို စက်တွင်းအက်ပ်၌ ပြသသည်။ Clipboard ကို သင်ကိုယ်တိုင် ကူးထည့်ခြင်း သို့မဟုတ် ကူးယူခြင်း ပြုမှသာ အသုံးပြုသည်။ ရွေးချယ်ဖွင့်ထားနိုင်သော စာသား အလိုအလျောက်ပြောင်းခြင်းသည် စက်တွင်း၌သာ လုပ်ဆောင်ပြီး clipboard ကို စောင့်ကြည့်ခြင်း မပြုပါ။ ရလဒ်ဖိုင်များနှင့် စစ်ဆေးချက်များကို သင်ရွေးသော စက်တွင်းဖိုင်လမ်းကြောင်း၌ သိမ်းဆည်းပြီး ParaEncoder က အင်တာနက်သို့ မတင်ပါ။ အချို့ဖိုင်အမျိုးအစားများကို ကြိုတင်ရလဒ်ကြည့်ရာတွင် စက်တွင်း၌ ယာယီဖိုင် ဖန်တီးနိုင်ပြီး အသုံးပြုပြီးနောက် ဖယ်ရှားသည်။ ပြန်စစ်ရန်အချက်များတွင် Zawgyi ဖြစ်နိုင်သော သို့မဟုတ် မသေချာသောစာသား၏ တည်နေရာ ပါဝင်နိုင်သဖြင့် ဂရုတစိုက် ပြန်စစ်ပါ။

၃။ ရွေးချယ်ဖွင့်နိုင်သော စက်တွင်း ပြောင်းလဲမှုမှတ်တမ်း
မှတ်တမ်းသိမ်းခြင်းကို မူလအတိုင်း ပိတ်ထားသည်။ သင်အတည်ပြုပြီးမှ ဖွင့်ပါက ParaEncoder သည် စက်တွင်း၌ ပြောင်းလဲမှုမှတ်တမ်း ၂၀၀ အထိ သိမ်းနိုင်သည်။ ဖိုင်အမည် (ဖိုင်လမ်းကြောင်းအပြည့်အစုံ မဟုတ်)၊ အချိန်နှင့် အရည်အသွေးအခြေအနေသာ သိမ်း၍ စာတမ်းပါစာသား အကြောင်းအရာများကို မသိမ်းပါ။ Settings တွင် မှတ်တမ်းကြည့်ခြင်း၊ ပိတ်ခြင်း သို့မဟုတ် ရှင်းခြင်း ပြုနိုင်သည်။ ပိတ်ခြင်းဖြင့် မှတ်တမ်းအသစ် မသိမ်းတော့ဘဲ ရှင်းခြင်းဖြင့် ယခင်မှတ်တမ်းများကို ဖယ်ရှားသည်။ Python နှင့် REST API အခြေခံလုပ်ဆောင်ချက်များသည် ထိုမှတ်တမ်းကို မသိမ်းပါ။

၄။ စက်တွင်း ဆက်တင်များနှင့် အတည်ပြုချက်
Desktop အက်ပ်သည် မျက်နှာပြင်ဘာသာစကား၊ မျက်နှာပြင်ဖောင့် ရွေးချယ်မှု၊ စာသား အလိုအလျောက်ပြောင်းခြင်းနှင့် လက်ခံထားသော မူဝါဒဗားရှင်း စသည့် စက်တွင်းဆက်တင်များ သိမ်းဆည်းသည်။ Office ဖောင့်ရွေးချယ်မှုနှင့် ကိုယ်တိုင်ဖွင့်ထားသော မှတ်တမ်းသည်လည်း စက်တွင်း၌သာ ရှိသည်။ မူဝါဒလက်ခံမှုအတွက် မူဝါဒဗားရှင်းနှင့် ရွေးထားသော မျက်နှာပြင်ဘာသာစကားကိုသာ သိမ်း၍ ရိုက်ထည့်ထားသည့် စာသား၊ စာတမ်းနှင့် ကိုယ်ရေးအထောက်အထား မသိမ်းပါ။ Help သို့မဟုတ် About တွင် မူဝါဒများကို ပြန်လည်ဖတ်နိုင်သည်။

၅။ ပြင်ပလင့်ခ်များနှင့် ရွေးချယ်နိုင်သော ဆော့ဖ်ဝဲများ
တရားဝင် ဝက်ဘ်ဆိုက်၊ Help၊ ပံ့ပိုးရေး၊ လူမှုကွန်ရက်နှင့် ဖောင့်ဒေါင်းလုဒ် လင့်ခ်များကို သင်နှိပ်မှသာ ဘရောက်ဇာ၌ ဖွင့်မည်။ ထိုဝက်ဘ်ဆိုက်များတွင် ၎င်းတို့၏ ကိုယ်ရေးအချက်အလက် မူဝါဒများ ရှိသည်။ လင့်ခ်ဖွင့်ရာတွင် သင့်စာတမ်း သို့မဟုတ် မူရင်းစာသားကို တွဲ၍ မပေးပို့ပါ။ လိုအပ်သော ဆော့ဖ်ဝဲအစိတ်အပိုင်းများ သို့မဟုတ် ဖောင့်များကို သီးခြား ထည့်သွင်းနိုင်သည်။ ပြင်ပ Installer၊ ဆော့ဖ်ဝဲသိုလှောင်ရုံ၊ ဘရောက်ဇာနှင့် စက်စနစ်တို့တွင် ကိုယ်ပိုင် ကိုယ်ရေးအချက်အလက် မူဝါဒများ ရှိသည်။ ပါဝင်သောဖောင့်များကို အက်ပ်အတွင်း ဖွင့်သုံးရုံသာဖြစ်၍ စက်စနစ်တွင် အလိုအလျောက် မတင်ပါ။

၆။ သင့်စက်နှင့် လျှို့ဝှက်စာတမ်းများ
ယုံကြည်စိတ်ချရသော စက်ကို အသုံးပြုပါ၊ မူရင်းစာတမ်းများ အရန်သိမ်းပါ၊ ရလဒ်ဖိုင်များနှင့် စက်တွင်းမှတ်တမ်းကို ဂရုစိုက် သိမ်းဆည်းပါ။ ParaEncoder သည် အခြားအက်ပ်များ၊ စက်စနစ်ဝန်ဆောင်မှုများ၊ clipboard ကိရိယာများ၊ အွန်လိုင်းသိုလှောင်မှု ထပ်တူပြုခြင်း သို့မဟုတ် သင်ရွေးထားသည့်ဖိုင်လမ်းကြောင်းသို့ ဝင်ရောက်နိုင်သူများကို မထိန်းချုပ်နိုင်ပါ။ လျှို့ဝှက်စာတမ်းများကို စက်တွင်း၌သာ ပြောင်းပြီး ယုံကြည်စိတ်မချရသော ပြင်ပဝန်ဆောင်မှုများကို ရှောင်ပါ။""",
}

LABELS={
"en":{
    "title":"Terms of Use and Privacy Policy",
    "intro":"Before using the desktop application, read both documents and choose whether to continue.",
    "review_intro":"Read the current Terms of Use and Privacy Policy. This review does not change your acceptance.",
    "version":"Policy version: {version}",
    "language":"Language",
    "terms":"Terms of Use",
    "privacy":"Privacy Policy",
    "consent":"I have read and agree to the Terms of Use and Privacy Policy.",
    "accept":"Accept and Continue",
    "decline":"Decline and Exit",
    "close":"Close",
    "notice":"Settings not saved",
    "not_saved":"Your acknowledgement is valid for this session, but it could not be saved. You may be asked again next time.",
},
"my":{
    "title":"အသုံးပြုမှု စည်းကမ်းချက်များနှင့် ကိုယ်ရေးအချက်အလက် မူဝါဒ",
    "intro":"Desktop အက်ပ်ကို အသုံးမပြုမီ စာရွက်စာတမ်းနှစ်ခုလုံးကို ဖတ်ရှုပြီး ဆက်လက်အသုံးပြုမပြု ရွေးချယ်ပါ။",
    "review_intro":"လက်ရှိ အသုံးပြုမှု စည်းကမ်းချက်များနှင့် ကိုယ်ရေးအချက်အလက် မူဝါဒကို ဖတ်ရှုနိုင်ပါသည်။ ဤသို့ ပြန်ဖတ်ခြင်းက ယခင်အတည်ပြုချက်ကို မပြောင်းလဲပါ။",
    "version":"မူဝါဒဗားရှင်း: {version}",
    "language":"ဘာသာစကား",
    "terms":"အသုံးပြုမှု စည်းကမ်းချက်များ",
    "privacy":"ကိုယ်ရေးအချက်အလက် မူဝါဒ",
    "consent":"စည်းကမ်းချက်များနှင့် မူဝါဒကို ဖတ်ရှုပြီး သဘောတူပါသည်။",
    "accept":"လက်ခံပြီး ဆက်သွားရန်",
    "decline":"မလက်ခံဘဲ ထွက်ရန်",
    "close":"ပိတ်ရန်",
    "notice":"ဆက်တင် မသိမ်းနိုင်ပါ",
    "not_saved":"ဤအကြိမ်အတွက် သင့်အတည်ပြုချက် အကျုံးဝင်ပါသည်။ ဆက်တင်တွင် မသိမ်းနိုင်သဖြင့် နောက်တစ်ကြိမ် ပြန်မေးနိုင်ပါသည်။",
},
}


class PolicyDialog(QDialog):
    """Modal on first run; a non-accepting, read-only review dialog thereafter."""
    def __init__(self, parent=None, *, language="en", review=False):
        super().__init__(parent)
        self.language=language if language in LABELS else "en"
        self.review=review
        self.setModal(True)
        self.setObjectName("guiPolicyDialog")
        self.setMinimumSize(620,420)
        self.resize(860,640)
        layout=QVBoxLayout(self);layout.setSpacing(12);layout.setContentsMargins(20,20,20,20)

        row=QHBoxLayout()
        self.heading=QLabel();self.heading.setObjectName("section");self.heading.setWordWrap(True);row.addWidget(self.heading,1)
        self.language_label=QLabel();row.addWidget(self.language_label)
        self.language_selector=QComboBox();self.language_selector.addItem("English","en");self.language_selector.addItem("မြန်မာ","my")
        self.language_selector.setCurrentIndex(self.language_selector.findData(self.language));row.addWidget(self.language_selector)
        layout.addLayout(row)
        self.intro=QLabel();self.intro.setWordWrap(True);layout.addWidget(self.intro)
        self.version=QLabel();layout.addWidget(self.version)

        self.documents=QTabWidget()
        self.terms_document=QPlainTextEdit();self.terms_document.setReadOnly(True)
        self.privacy_document=QPlainTextEdit();self.privacy_document.setReadOnly(True)
        self.documents.addTab(self.terms_document,"");self.documents.addTab(self.privacy_document,"")
        layout.addWidget(self.documents,1)

        self.consent=QCheckBox();self.consent.setObjectName("policyConsent");self.consent.setChecked(False)
        # Explicit indicators remain visible against the dark GUI palette.
        check_icon=(Path(__file__).parent/"assets"/"policy-check.svg").resolve().as_posix()
        self.consent.setStyleSheet(f"""
            QCheckBox#policyConsent {{ spacing:10px; padding:4px; }}
            QCheckBox#policyConsent::indicator {{ width:18px; height:18px;
                border:2px solid #b7dce3; border-radius:4px; background:#172432; }}
            QCheckBox#policyConsent::indicator:checked {{ image:url("{check_icon}");
                background:#087e87; border-color:#96e7e4; }}
            QCheckBox#policyConsent::indicator:hover {{ border-color:#ffffff; }}
            QCheckBox#policyConsent::indicator:focus {{ border-color:#ffffff; }}
            QCheckBox#policyConsent:focus {{ border:1px dashed #96e7e4; border-radius:4px; }}
        """)
        self.consent.setVisible(not review);layout.addWidget(self.consent)
        actions=QHBoxLayout();actions.addStretch()
        self.decline_button=QPushButton();self.decline_button.setAutoDefault(False)
        self.decline_button.clicked.connect(self.reject)
        actions.addWidget(self.decline_button)
        self.accept_button=QPushButton();self.accept_button.setObjectName("primary")
        self.accept_button.setAutoDefault(False);self.accept_button.setEnabled(False);self.accept_button.setVisible(not review)
        self.accept_button.clicked.connect(self.accept);actions.addWidget(self.accept_button)
        layout.addLayout(actions)

        self.consent.toggled.connect(self.accept_button.setEnabled)
        self.language_selector.currentIndexChanged.connect(self._language_changed)
        self._render()

    def _language_changed(self):
        self.language=self.language_selector.currentData()
        # A language change requires a fresh acknowledgement of the same two
        # documents rather than implicitly preserving an earlier checkmark.
        if not self.review:self.consent.setChecked(False)
        self._render()

    def _render(self):
        labels=LABELS[self.language]
        self.setWindowTitle(labels["title"])
        self.heading.setText(labels["title"])
        self.language_label.setText(labels["language"])
        self.intro.setText(labels["review_intro" if self.review else "intro"])
        self.version.setText(labels["version"].format(version=POLICY_VERSION))
        self.documents.setTabText(0,labels["terms"])
        self.documents.setTabText(1,labels["privacy"])
        self.terms_document.setPlainText(TERMS[self.language])
        self.privacy_document.setPlainText(PRIVACY[self.language])
        self.consent.setText(labels["consent"])
        self.accept_button.setText(labels["accept"])
        self.decline_button.setText(labels["close" if self.review else "decline"])

    def accept(self):
        if not self.review and self.consent.isChecked():
            super().accept()


def policy_accepted(settings):
    """Accept only the exact current version; old or missing values prompt again."""
    return settings.value(ACCEPTED_VERSION_KEY,"",type=str)==POLICY_VERSION


def confirm_startup_policy(settings):
    """Never open the main window after decline/close; save only explicit consent."""
    if policy_accepted(settings):
        return True
    app=QApplication.instance()
    quit_on_close=app.quitOnLastWindowClosed()
    # The gate may be the only top-level window. Avoid scheduling an app quit
    # as it closes between acceptance and the creation of the real main window.
    app.setQuitOnLastWindowClosed(False)
    try:
        dialog=PolicyDialog(language=settings.value("language","en",type=str))
        if dialog.exec()!=QDialog.DialogCode.Accepted or not dialog.consent.isChecked():
            return False
        settings.setValue(ACCEPTED_VERSION_KEY,POLICY_VERSION)
        settings.setValue("language",dialog.language)
        settings.sync()
        if settings.status()!=QSettings.Status.NoError:
            labels=LABELS[dialog.language]
            QMessageBox.information(None,labels["notice"],labels["not_saved"])
        return True
    finally:
        app.setQuitOnLastWindowClosed(quit_on_close)


def show_policy_review(parent, language):
    """Review either language without writing to settings or changing consent."""
    PolicyDialog(parent,language=language,review=True).exec()
