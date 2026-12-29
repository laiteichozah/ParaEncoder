# ParaEncoder

**ကိုယ်ရေးအချက်အလက် လုံခြုံရေးကို ဦးစားပေးသော မြန်မာစာ ဇော်ဂျီ → Unicode ပြောင်းလဲရေးကိရိယာ။** ဖိုင်နှင့် စာသားများကို server ဆီ မပို့ဘဲ ကိုယ့်စက်တွင်သာ ပြောင်းလဲနိုင်ပါသည်။

[![PyPI](https://img.shields.io/pypi/v/paraencoder)](https://pypi.org/project/paraencoder/) [![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE) · [English](README.md) · [နောက်ဆုံး Release](https://github.com/laiteichozah/ParaEncoder/releases/latest)

ဖန်တီးသူ – [လိုင်သိန်း (Laitei)](https://laitei.dev)။ အခမဲ့ Open Source ဖြစ်ပါသည်။

## ဘာကြောင့် ParaEncoder ကို ရွေးချယ်သင့်သလဲ

AI ကိရိယာများနှင့် အွန်လိုင်း converter များလည်း ဇော်ဂျီစာကို ပြောင်းပေးနိုင်ပါသည်။ သို့သော် လျှို့ဝှက်စာရွက်စာတမ်းများ ကိုင်တွယ်ရသူ သို့မဟုတ် ကိုယ်ပိုင်ဖိုင်များကို ကိုယ့်စက်ထဲတွင်သာ ထားချင်သူများအတွက် **ParaEncoder ကို local တွင် အသုံးပြုရန် အကြံပြုပါသည်။** ဖိုင်များကို အွန်လိုင်းဝန်ဆောင်မှုဆီ တင်စရာမလိုဘဲ မိမိစက်ထဲတွင် ပြောင်းလဲနိုင်ပြီး conversion အတွင်း telemetry နှင့် network request မပို့ပါ။ ပုံမှန် local conversion အတွက် AI service သို့မဟုတ် account မလိုအပ်ပါ။

| အားသာချက် | အသုံးဝင်ပုံ |
| --- | --- |
| 🔒 Data safety | မူရင်းဖိုင်ကို ထိန်းထားပြီး ရှိပြီးသား output အစားထိုးရန် အတည်ပြုခိုင်းပါသည်။ |
| 📁 Batch conversion | Folder တစ်ခုလုံး၊ subfolder များအပါအဝင် တစ်ခါတည်း Preview/Convert လုပ်နိုင်ပါသည်။ |
| 📄 ဖိုင်အမျိုးအစားများ | Word၊ Excel၊ PowerPoint၊ ODT နှင့် စာသားဖိုင် စုစုပေါင်း extension ၇၂ မျိုး။ |
| 🧭 အသုံးပြုရလွယ်ကူမှု | English/မြန်မာ Desktop GUI၊ Guided Mode နှင့် Direct CLI သုံးနိုင်ပါသည်။ |
| 🔎 အရည်အသွေး | မပြောင်းမီ Preview၊ ပြောင်းပြီး Quality Check နှင့် Manual Review နေရာအတိအကျ ဖော်ပြနိုင်ပါသည်။ |
| ⚙️ မိမိလိုအပ်သလို ရွေးချယ်နိုင်မှု | Python API၊ Local REST API၊ လိုအပ်သည့် package များနှင့် opt-in History ပါဝင်ပါသည်။ |

> [!CAUTION]
> ParaEncoder ကို local တွင်အသုံးပြုပါက conversion အတွင်း telemetry မပို့ဘဲ စက်တွင်း၌သာ လုပ်ဆောင်ပါသည်။ သို့သော် အခြား website သို့မဟုတ် hosted API များက input ကို သိမ်းဆည်းနိုင်ပါသည်။ **လျှို့ဝှက် Office ဖိုင်များကို အွန်လိုင်းပေါ် မတင်ဘဲ ParaEncoder ကို pip ဖြင့် local install လုပ်ပြီး သုံးပါ။** အရေးကြီးဖိုင်များကို backup ယူထားပါ။ စာရွက်ပုံစံအားလုံး တစ်ထပ်တည်းကျန်မည်ဟု အာမမခံပါ။

> [!IMPORTANT]
> မြန်မာဘာသာစကား ဇော်ဂျီ → Unicode ပြောင်းရန် အဓိကရည်ရွယ်ပါသည်။ ရှမ်း၊ မွန်၊ ကရင်၊ ပိုးကရင် နှင့် အခြား မြန်မာအက္ခရာ အသုံးပြုသည့် ဘာသာစကားများကို အပြည့်အဝ ထောက်ပံ့ခြင်း မရှိသေးပါ။ မသေချာသောစာသားကို မပြောင်းဘဲ ကိုယ်တိုင်ပြန်စစ်ရန် သတိပေးပါမည်။ တိုင်းရင်းသားစာများ ပိုမိုပံ့ပိုးနိုင်ရန် ဆက်လက်ကြိုးစားနေပါသည်။

## စတင်အသုံးပြုနည်း

Python 3.9 နှင့်အထက် လိုအပ်ပါသည်။

```sh
pip install --upgrade paraencoder
para
```

မိမိလိုအပ်သည့် အပိုင်းကိုသာ ထည့်သွင်းနိုင်ပါသည်။

| လိုအပ်သည့် Feature | Install command |
| --- | --- |
| Office ဖိုင်များ | `pip install --upgrade "paraencoder[office]"` |
| ဘာသာပြန်ဖိုင် စစ်ဆေးမှု | `pip install "paraencoder[verify]"` |
| Local REST API | `pip install "paraencoder[api]"` |
| GUI မပါသော optional feature အားလုံး | `pip install "paraencoder[all]"` |
| Windows/Linux Desktop GUI (Office/Verify ပါဝင်) | `pip install --upgrade "paraencoder[gui]"` |
| Desktop GUI နှင့် optional feature အားလုံး | `pip install --upgrade "paraencoder[all,gui]"` |

**Android/Termux:** lxml ကို compile လုပ်ရာတွင် ကြာနေပါက `pkg install python-lxml` ပြီးမှ Office extra ကို install လုပ်ပါ။ REST API dependency အတွက် Rust build လိုအပ်နိုင်သောကြောင့် API မလိုပါက `[all]` မတင်ဘဲ `[office]` သာ သုံးပါ။ `[all]` တွင် Qt GUI မပါသောကြောင့် Termux အတွက် သီးခြား GUI dependencies မလိုပါ။

## Guided Interactive Mode — Command မမှတ်မိလည်း သုံးနိုင်သည်

`para` ရိုက်ပြီး နံပါတ် **2** (recommended) ကို ရွေး၍ Enter နှိပ်ပါ။ Startup မျက်နှာပြင်တွင် Resources links၊ Privacy notice၊ ဘာသာစကားကန့်သတ်ချက်နှင့် package ရှိ/မရှိကို ဖော်ပြပါသည်။ Dependency setup အတွက် ပထမ menu မှ **3** ကို ရွေးနိုင်ပြီး အတည်ပြုမှသာ လိုအပ်သည့် package တင်ပေးပါမည်။

<img src="https://raw.githubusercontent.com/laiteichozah/ParaEncoder/main/docs/assets/guided-v0.2.4.png" width="720" alt="ParaEncoder v0.2.4 Guided Mode မူရင်း terminal ရလဒ်မှ ပြထားသောပုံ">

### Word သို့မဟုတ် Office ဖိုင် ပြောင်းနည်း (၅ ဆင့်)

1. **1 — Convert a file** ကို ရွေးပါ။
2. ဖိုင်လမ်းကြောင်း ရိုက်ပါ သို့မဟုတ် **F** နှိပ်၍ ဖိုင်ရွေးပါ (Termux Downloads အပါအဝင်)။
3. ပြောင်းမည့်ရလဒ်ကို Preview ကြည့်ပါ။ လိုအပ်ပါက နမူနာစာသား သို့မဟုတ် JSON report ကြည့်နိုင်ပါသည်။
4. အတည်ပြုပြီး ထုတ်ဖိုင်အမည် ရွေးပါ။ Extension မထည့်လျှင် အလိုအလျောက် ဖြည့်ပေးပါမည်။ ရှိပြီးသား output ကို အစားထိုးမလား Yes/No မေးမည် (ပုံသေ No)။
5. Quality Check နှင့် သတိပေးထားသောနေရာများ ပြန်စစ်ပါ။ မူရင်း input ဖိုင် မပြောင်းလဲပါ။

### Guided Mode ရွေးချယ်စရာများ

| နံပါတ် | လုပ်ဆောင်ချက် |
| --- | --- |
| 1 | Preview ကြည့်ပြီး ဖိုင်ပြောင်းခြင်း |
| 2 | ဖိုင်၏ encoding နှင့် format ကို မပြောင်းဘဲ စစ်ဆေးခြင်း |
| 3 | Preview / dry-run |
| 4 | Folder တစ်ခုလုံး Batch Conversion |
| 5 | ကူးထည့်ထားသောစာသားကို ပြောင်းခြင်း |
| 6 | Local REST API အသုံးပြုနည်း |
| 7 | ParaEncoder အကြောင်း၊ privacy နှင့် support |
| 8 | Guided Help |
| 9 | Dependency အခြေအနေနှင့် install setup |
| 10 | Unicode Quality Check |
| 11 | Local History (ကိုယ်တိုင်ဖွင့်မှ သိမ်းပါသည်) |
| 12 | Manual Review Report |
| 13 | မြန်မာ Unicode font ရွေးချယ်မှု |
| 0 | အရင် Menu သို့ ပြန်ခြင်း |
| Q | ထွက်ရန် Yes/No အတည်ပြုချက် (ပုံသေ No) |

[Startup မျက်နှာပြင် ကြည့်ရန်](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/assets/startup-v0.2.4.png)။ အနီရောင် privacy ဘောင်၊ support QR နှင့် နှိပ်နိုင်သည့် resource links များ ပါဝင်ပါသည်။ အရောင်ပိတ်ရန် `NO_COLOR=1`၊ hyperlink ပိတ်ရန် `PARA_HYPERLINKS=0` သတ်မှတ်နိုင်ပါသည်။

## Command-line Mode

`para` ဖွင့်၍ **1** ရွေးခြင်း သို့မဟုတ် terminal တွင် command တိုက်ရိုက် ရိုက်ခြင်းဖြင့် သုံးနိုင်ပါသည်။ Mode 1 တွင် `help`၊ `help convert`၊ `about`၊ `deps`၊ `install office`၊ `back` စသည်တို့ကို ရိုက်နိုင်ပါသည်။

```sh
para --help
para --version
para detect --input document.docx
para preview --input document.docx
para convert --input document.docx --output document_unicode
para convert --input spreadsheet.xlsx --output spreadsheet_unicode
para convert --input slides.pptx --output slides_unicode
para verify --input locale.po
para quality --input document_unicode.docx
para review --input document_unicode.docx --report review.json
```

### ဖိုင်အများအပြား တစ်ခါတည်း ပြောင်းခြင်း (Batch)

မပြောင်းမီ folder တစ်ခုလုံး Preview စစ်ရန်:

```sh
para batch --input ./documents --recursive --dry-run --report preview.json
```

သီးခြား output folder ထဲသို့ ပြောင်းရန်:

```sh
para batch --input ./documents --output ./converted --recursive --report conversion.json
```

ရှိပြီးသား output၊ မထောက်ပံ့သေးသောဖိုင်၊ symlink တို့ကို ကျော်ပါမည်။ မပြောင်းရန်လိုသောဖိုင်ကို မူရင်းအတိုင်း copy လုပ်ပါမည်။ ဖိုင်တစ်ခု error ဖြစ်လည်း ကျန်ဖိုင်များ ဆက်လက်လုပ်ဆောင်နိုင်ပါသည်။

## ထောက်ပံ့သော ဖိုင်အမျိုးအစားများ (extension ၇၂ မျိုး)

| အုပ်စု | ဖိုင်အမျိုးအစား |
| --- | --- |
| Office | `.docx`, `.xlsx`, `.xlsm`, `.odt`, `.pptx` |
| Text | `.txt`, `.text`, `.log`, `.md`, `.rst`, `.asc`, `.note`, `.nfo`, `.readme` |
| Web/Data | `.html`, `.htm`, `.xhtml`, `.xml`, `.json`, `.yaml`, `.yml`, `.csv`, `.tsv` |
| Localization | `.po`, `.pot`, `.arb`, `.xlf`, `.xliff`, `.sdlxliff`, `.resx`, `.tmx`, `.tbx`, `.strings`, `.ftl` |
| Documentation | `.tex`, `.latex`, `.adoc`, `.org`, `.wiki`, `.mediawiki`, `.texi`, `.man` |
| Config | `.ini`, `.cfg`, `.conf`, `.properties`, `.env`, `.toml`, `.lock` |
| Code | `.py`, `.js`, `.mjs`, `.cjs`, `.ts`, `.java`, `.c`, `.cpp`, `.h`, `.cs`, `.php`, `.rb`, `.go`, `.rs`, `.sh`, `.bat`, `.ps1`, `.sql` |
| Subtitle (စာသား) | `.srt`, `.vtt`, `.sub` |
| အခြား | `.eml`, `.mbox` |

Word၊ Excel၊ PowerPoint နှင့် ODT တွင် Zawgyi font အချက်အလက်အပေါ် အခြေခံ၍ ပြောင်းပေးပြီး Pyidaungsu ရှိပါက ဦးစားပေးပြီး မရှိပါက စက်ထဲရှိ မြန်မာ Unicode font ကို ရွေးချယ်ပါသည်။ PowerPoint slide စာသား၊ ဇယား၊ text box နှင့် notes ကို ပြောင်းနိုင်ပါသည်။ Font ပြောင်းလဲမှုကြောင့် စာကြောင်းအရှည်နှင့် page layout အနည်းငယ် ကွာနိုင်ပါသည်။ Macro-enabled Word/PowerPoint ကို မထောက်ပံ့ပါ။ တကယ် macro ပါသော XLSM ကို သီးခြားစစ်ရပါမည်။

Google Docs၊ Sheets၊ Slides ဖိုင်များကို `.docx`၊ `.xlsx`၊ `.pptx` သို့မဟုတ် ထောက်ပံ့သော `.odt` အဖြစ် download/export လုပ်ပြီး local ပြောင်းနိုင်ပါသည်။ Google-native shortcut ဖိုင်ကို တိုက်ရိုက် မပြောင်းနိုင်ပါ။

Code နှင့် ဘာသာပြန်ဖိုင်များကို ပြောင်းရာတွင် key၊ variable၊ syntax မပျက်ကြောင်း ကိုယ်တိုင်စစ်ဆေးပါ။ Verify သည် ဘာသာပြန်အဓိပ္ပာယ်ကို အာမမခံပါ။ Binary subtitle နှင့် PDF ကို မထောက်ပံ့သေးပါ။ [စမ်းသပ်မှုနှင့် ကန့်သတ်ချက်များ](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/FORMAT_TESTS.md)။

## Quality Check၊ Manual Review နှင့် History

ပြောင်းပြီးသားဖိုင်မှာ ဇော်ဂျီကျန်ရှိမှု၊ Unicode နှင့် မသေချာသော ရှမ်း၊ မွန်၊ ကရင်စသည့်စာများကို စစ်ဆေးပေးပါသည်။ Manual Review သည် Excel sheet/cell၊ PowerPoint slide/notes၊ Word/ODT paragraph နှင့် text run၊ စာသားဖိုင် line/column တို့ကို ဖော်ပြပါသည်။ Word စာမျက်နှာနံပါတ်ကို မခန့်မှန်းပါ။ `--show-text` ကို ကိုယ်တိုင်ရွေးမှသာ စာနမူနာပါဝင်ပါသည်။

History ကို **ပုံသေပိတ်ထားပါသည်**။ `para history enable` ဖြင့်သာ ဖွင့်နိုင်ပြီး ဖိုင်အမည်၊ အချိန်နှင့် quality status (မှတ်တမ်း ၂၀၀ အထိ) ကို စက်တွင်း၌သာ သိမ်းပါသည်။ စာသား၊ ဖိုင်လမ်းကြောင်းအပြည့်နှင့် telemetry မသိမ်း/မပို့ပါ။ `para history show`၊ `para history disable`၊ `para history clear` ဖြင့် စီမံနိုင်ပါသည်။

## Python API နှင့် Local REST API

```python
from para import detect_encoding, zg_to_unicode
from para.io import convert_file
from para.quality import quality_check

print(detect_encoding("ေတာင္"))
print(zg_to_unicode("ေတာင္"))
convert_file(input_path="document.docx", output_path="document_unicode")
print(quality_check("document_unicode.docx"))
```

```sh
pip install "paraencoder[api]"
para serve --port 8000
```

Browser တွင် `http://127.0.0.1:8000/docs` ကို ဖွင့်၍ Swagger UI မှ endpoint များကို စမ်းသပ်နိုင်ပါသည်။ API တွင် health၊ detect၊ convert၊ verify၊ preview၊ convert-file၊ quality နှင့် review ပါဝင်ပါသည်။ Localhost တွင်သာ ပုံသေဖွင့်ပြီး upload 5 MiB ကန့်သတ်ထားပါသည်။ Authentication မပါသောကြောင့် public internet ပေါ် တိုက်ရိုက် မဖွင့်ပါနှင့်။ [မြန်မာ API လမ်းညွှန်](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/API.my.md)။

## Documentation နှင့် ပံ့ပိုးမှု

- [မြန်မာ အသုံးပြုလမ်းညွှန်](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/USER_GUIDE.my.md) · [English](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/USER_GUIDE.md)
- [မြန်မာ Python/REST API လမ်းညွှန်](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/API.my.md) · [English](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/API.md)
- [Changelog](https://github.com/laiteichozah/ParaEncoder/blob/main/CHANGELOG.md) · [Bug report / Feature request](https://github.com/laiteichozah/ParaEncoder/issues)
- v0.2.4 တွင် **စမ်းသပ်ချက် ၂၃၃ ခု အောင်မြင်**ပြီး ဖိုင် extension ၇၂ မျိုးကို နမူနာဖြင့် စမ်းထားပါသည်။

ParaEncoder ၏ feature အားလုံး အခမဲ့ဖြစ်ပါသည်။ ပံ့ပိုးလိုပါက [Buy Me a Coffee](https://buymeacoffee.com/laitei) မှတစ်ဆင့် စိတ်ကြိုက် လှူဒါန်းနိုင်ပါသည်။

<a href="https://buymeacoffee.com/laitei"><img src="https://raw.githubusercontent.com/laiteichozah/ParaEncoder/main/docs/assets/support-qr.png" width="150" alt="ပံ့ပိုးလိုပါက QR Scan ဖတ်ပါ"></a>

**License:** [MIT](https://github.com/laiteichozah/ParaEncoder/blob/main/LICENSE) · ဖန်တီးသူ [လိုင်သိန်း (Laitei)](https://laitei.dev)။

## v0.3.0 အသစ်ပါဝင်ချက်

- Word၊ Excel၊ PowerPoint နှင့် ODT တွင် မြန်မာစာအတွက် Pyidaungsu ကို ဦးစားပေးပြီး ရှိပြီးသား သင့်တော်သော English၊ Chinese၊ Thai၊ Hindi font များကို ထိန်းသိမ်းပါသည်။
- `para fonts list`၊ `para fonts show`၊ `para fonts set "Pyidaungsu"`၊ `para fonts reset` သို့မဟုတ် Guided Mode နံပါတ် 13 ဖြင့် font ရွေးချယ်နိုင်ပါသည်။ `--myanmar-font` ဖြင့် တစ်ကြိမ်စာ ရွေးချယ်နိုင်ပါသည်။
- မြန်မာစာလုံးတွဲ အစီအစဉ်အမှားကို ပြင်ဆင်ထားပြီး မသေချာသော မူရင်းစာကို မခန့်မှန်းပါ။
- Excel formula နှင့် rich text ကို ထိန်းသိမ်းပြီး ပြောင်းလဲထားသော workbook တွင် တွက်ချက်မှု ပြန်လုပ်ရန် သတ်မှတ်ပေးပါသည်။ Excel တွင် ဖွင့်ပြီး ပြန်တွက်ရန် လိုနိုင်ပါသည်။
- Font ကို အလိုအလျောက် download သို့မဟုတ် embed မလုပ်ပါ။ ပြောင်းပြီးသားဖိုင်ကို မျက်မြင် ပြန်စစ်ပါ။

## v0.2.5 အသစ်ပါဝင်ချက်

ဖိုင်ကြီးများ လုပ်ဆောင်ရာတွင် လက်ရှိအဆင့်နှင့် activity indicator ကို terminal တွင် ပြသပါသည်။ Batch မှာ ပြီးစီး/ကျော်/မအောင်မြင်သော ဖိုင်အရေအတွက်ပေါ် အခြေခံ၍ ရာခိုင်နှုန်းအမှန်ကို ဖော်ပြပါသည်။ ဖိုင်တစ်ခုအတွင်း ပြီးစီးနှုန်းကို မခန့်မှန်းပါ။ JSON နှင့် redirected output တွင် animation မပါပါ။

LibreOffice Calc `.ods` နှင့် Impress `.odp` ဖိုင်များကို CLI၊ Guided Mode နှင့် REST API တို့တွင် `verify`၊ `quality`၊ `review` ဖြင့် မူရင်းဖိုင် မပြောင်းဘဲ စစ်ဆေးနိုင်ပါသည်။ XML အချက်အလက်ကိုသာ စစ်ဆေးပြီး formula နှင့် script များကို မ run ပါ။ ODS/ODP ကို convert/preview/batch convert မထောက်ပံ့သေးပါ။ အရင် extension ၇၂ မျိုးကို ပြောင်းနိုင်ဆဲဖြစ်ပါသည်။

## Desktop GUI (v0.4.0)

Direct CLI (`para convert`), Guided CLI (`para`) နှင့် Desktop GUI (`para --gui` သို့မဟုတ် `para-gui`) သုံးမျိုး အသုံးပြုနိုင်ပါသည်။ Windows/Linux တွင် `python -m pip install --upgrade "paraencoder[gui]"` ဖြင့် GUI၊ Office နှင့် Verify dependencies တင်ပြီး `para-gui` ရိုက်၍ ဖွင့်ပါ။ REST API ပါလိုပါက `[all,gui]` သုံးပါ။ `[all]` တွင် Qt GUI မပါပါ။ Termux တွင် ရှိပြီးသား CLI နှစ်မျိုးကို ဆက်သုံးနိုင်သည်။ မူရင်းဖိုင် မပြောင်းလဲဘဲ output အသစ်ထုတ်ပေးပါသည်။ ဖိုင်များကို upload မပြုလုပ်ပါ။


### Force Zawgyi နှင့် ဘာသာစကားရွေးချယ်ခြင်း

Desktop GUI တွင် စာသားနှင့် ဖိုင်ပြောင်းလဲမှုအတွက် **Force Zawgyi** ကို ပုံသေရွေးထားပါသည်။ Guided Mode တွင်လည်း ဖိုင်၊ preview နှင့် ကူးထည့်ထားသော စာသားကို ပြောင်းလဲရာတွင် ပုံသေရွေးထားပါသည်။ မူရင်းစာသား အားလုံးသည် ဇော်ဂျီဖြစ်ကြောင်း သေချာမှသာ အသုံးပြုပါ။ Force သည် အလိုအလျောက်စစ်ဆေးမှုကို ကျော်လွှားသဖြင့် Unicode၊ ရောနှောနေသောစာသားနှင့် တိုင်းရင်းသားဘာသာစာသားများ ပျက်စီးနိုင်ပါသည်။ မသေချာပါက GUI တွင် Force အမှန်ခြစ်ဖြုတ်ပါ သို့မဟုတ် Guided Mode တွင် **Auto** ရွေးပါ။ ဖိုင်မပြောင်းမီ တူညီသော ရွေးချယ်မှုဖြင့် Preview စစ်ဆေးပါ။ Batch၊ Direct CLI နှင့် REST API တို့တွင် ပုံသေအတိုင်း Auto ဖြင့် စစ်ဆေးပါသည်။

Desktop GUI တွင် စာသားနှင့် ဖိုင်အချက်အလက်များ မပြောင်းလဲဘဲ English နှင့် မြန်မာ ဘာသာစကား ပြောင်းနိုင်ပါသည်။ Help၊ About နှင့် Settings တို့တွင် တရားဝင်လင့်ခ်များ၊ ကိုယ်ရေးအချက်အလက်ဆိုင်ရာ ရှင်းလင်းချက်နှင့် စက်တွင်းဆက်တင်များ ကြည့်နိုင်ပါသည်။


### Desktop GUI ဖောင့်များ

English နှင့် မြန်မာ GUI နှစ်မျိုးလုံးတွင် Myanmar Para Mono 0.01 Regular ကို စက်တွင်း Qt app အတွက်သာ အသုံးပြုပါသည်။ ပါဝင်သော TTF ကို OS အတွင်း အလိုအလျောက် မထည့်သွင်းပါ။ Myanmar Para Mono 0.01 Regular/Bold၊ Pyidaungsu 2.5.3 Regular နှင့် Noto Sans Myanmar 2.107 Regular မူရင်း TTF ဖောင့်များ၊ OFL 1.1 နှင့် မူပိုင်ခွင့်မှတ်တမ်းများကို `para/assets/fonts` တွင် ထည့်ထားပါသည်။

Office ရလဒ်ဖောင့် ဆက်တင်သည် GUI ဖောင့်နှင့် သီးခြားဖြစ်ပါသည်။ Automatic သည် စက်ထဲတွင် ထည့်ပြီးသား ဖောင့်များကို စစ်ဆေးရွေးချယ်၍ Pyidaungsu ရှိပါက ဦးစားပေးသည်။ ပါဝင်သောဖောင့်ကို ကိုယ်တိုင်ရွေးပါက ရလဒ်ဖိုင်တွင် ဖောင့်အမည်သာ သတ်မှတ်မည်ဖြစ်ပြီး ဖိုင်ဖွင့်မည့်စက်၌ ဖောင့်ကို သီးခြားထည့်သွင်းရန် လိုနိုင်ပါသည်။ Microsoft Myanmar Text ကို စက်ထဲတွင် ထည့်ထားမှသာ ရွေးနိုင်ပြီး package ထဲ မထည့်ပါ။

Help တွင် Full Help ကို နှိပ်မှသာ သက်ဆိုင်ရာ ဘာသာစကားဖြင့် တရားဝင် ဝက်ဘ်ဆိုက် ဖွင့်မည်ဖြစ်ပါသည်။


### ဖောင့်ကို ကိုယ်တိုင် ထည့်သွင်းခြင်း

Desktop **ဆက်တင်များ → ဖောင့် ဒေါင်းလုဒ်နှင့် ကိုယ်တိုင် ထည့်သွင်းခြင်း** တွင် Myanmar Para Mono၊ Noto Sans Myanmar နှင့် Pyidaungsu တို့၏ တရားဝင် ဝက်ဘ်ဆိုက်လင့်ခ်များကို တစ်ခုချင်း ထည့်ထားပါသည်။ **ပါဝင်သော TTF ဖွင့်ရန်** ကို နှိပ်ပါက အင်တာနက်မလိုဘဲ စက်ထဲရှိ ဖောင့်ကြည့်ရှုသည့် အက်ပ်ဖြင့် ဖွင့်နိုင်သည်။ Word တွင် သုံးလိုမှ Install ကို ကိုယ်တိုင်နှိပ်ပါ။ ထို့နောက် ဖောင့်အခြေအနေကို ပြန်စစ်၍ လိုအပ်ပါက Office ကို ပိတ်ပြီး ပြန်ဖွင့်ပါ။ ဖောင့်များကို စက်စနစ်၌ ParaEncoder က အလိုအလျောက် မထည့်သွင်းပါ။ Myanmar Text သည် စက်တွင် ထည့်ထားမှသာ သုံးနိုင်ပါသည်။


### Desktop ကို ပထမဆုံးဖွင့်ခြင်း

အသုံးပြုမှု စည်းကမ်းချက်များနှင့် ကိုယ်ရေးအချက်အလက်ဆိုင်ရာ မူဝါဒကို English သို့မဟုတ် မြန်မာဘာသာဖြင့် ဖတ်ရှုပြီး သဘောတူလက်ခံမှ Desktop ကို စတင်သုံးနိုင်ပါမည်။ လက်မခံပါက သို့မဟုတ် ပိတ်လိုက်ပါက အက်ပ်မှ ထွက်ပါမည်။ လက်ခံထားသော မူဝါဒဗားရှင်းကို စက်တွင်း ဆက်တင်တွင်သာ သိမ်းထားပြီး မူဝါဒပြောင်းလဲပါက ထပ်မံမေးမြန်းပါမည်။ Help/About မှ အချိန်မရွေး ပြန်ဖတ်နိုင်ပါသည်။ အကောင့်၊ ဖိုင်တင်ခြင်း သို့မဟုတ် အင်တာနက်ဆက်သွယ်မှု မလိုအပ်ပါ။ MIT လိုင်စင်အခွင့်အရေးများ မပြောင်းလဲပါ။ CLI၊ Guided Mode နှင့် REST API တို့ကို မကန့်သတ်ပါ။

### စာသား အလိုအလျောက် ပြောင်းခြင်း

စာသားအပိုင်းတွင် Auto convert ကို ရွေးနိုင်ပြီး ပုံသေ ပိတ်ထားပါသည်။ ဖွင့်ထားပါက စာရိုက်ပြီး သို့မဟုတ် ကူးထည့်ပြီး ခဏအကြာတွင် ဇော်ဂျီဖြစ်နိုင်ကြောင်း စည်းမျဉ်းအခြေပြု စစ်ဆေးတွေ့ရှိမှ ရွေးထားသည့် Force သို့မဟုတ် Auto mode ဖြင့် ရလဒ်ကို ပြောင်းပေးပါမည်။ Unicode ဖြစ်ပြီးသား၊ ရောနှောနေသော၊ မသေချာသော၊ မြန်မာအက္ခရာမပါသော စာသားကို အလိုအလျောက် Force မလုပ်ပါ။ စစ်ဆေးချက်သည် အာမခံချက် မဟုတ်ပါ။ Unicode ဖြစ်နိုင်၍ မပြောင်းထားသော စာသားအတွက် အစိမ်းရောင်၊ မသေချာမှုနှင့် Force သတိပေးချက်အတွက် ပယင်းရောင်၊ ပြောင်းလဲမှု မအောင်မြင်ပါက အနီရောင် ပြပါသည်။ Auto convert ဖွင့်ထားစဉ် Unicode ဖြစ်နိုင်သော သို့မဟုတ် မြန်မာအက္ခရာမပါသော စာသားအတွက် Convert ခလုတ်ကို ပိတ်ထားမည်။ စာသားပြောင်းလဲပါက သို့မဟုတ် Auto convert ပိတ်ပါက ပြန်သုံးနိုင်ပါသည်။ Force ဖြင့် ကိုယ်တိုင် ပြောင်းလိုပါက သေချာမသိနိုင်သော စာသား သို့မဟုတ် Unicode ဖြစ်နိုင်သော စာသားအတွက် အတည်ပြုရန် မေးပါမည်။ မူရင်းစာသားကို မပြောင်းပါ။ စာသားများလွန်းပါက သို့မဟုတ် ဖိုင်များ ပြောင်းရန် မူလ manual နည်းကို သုံးပါ။ Windows တွင် package အသစ်ထည့်သွင်းမီ လည်ပတ်နေသော ParaEncoder GUI ကို ပိတ်ပါ။


Desktop ဆက်တင်များတွင် **မျက်နှာပြင် ဖောင့်** ကို သီးခြား ရွေးနိုင်ပါသည်။ ပုံသေ Myanmar Para Mono ဖြစ်ပြီး Pyidaungsu၊ Noto Sans Myanmar သို့မဟုတ် စက်တွင် ထည့်ထားပြီးသား Myanmar Text ကို ရွေးနိုင်ပါသည်။ ရွေးချယ်မှုကို စက်တွင်သာ မှတ်ထားပြီး အက်ပ် ပြန်ဖွင့်ခြင်း၊ ဘာသာစကားပြောင်းခြင်းတို့တွင် ဆက်သုံးမည်။ Office ရလဒ်ဖောင့်နှင့် မူရင်း/ရလဒ်စာသားများ မပြောင်းပါ။ ParaEncoder အမှတ်တံဆိပ်ခေါင်းစဉ်သည် Myanmar Para Mono Bold အတိုင်း ကျန်နေမည်။
