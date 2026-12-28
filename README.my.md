# ParaEncoder

[English](README.md) | မြန်မာ

**မြန်မာစာ Zawgyi မှ Unicode သို့ လုံခြုံစိတ်ချစွာ ပြောင်းလဲနိုင်ရန် ဖန်တီးထားသော အခမဲ့ Open Source Python tool ဖြစ်ပါသည်။**

ဖန်တီးသူ - [လိုင်သိန်း (Laitei)](https://laitei.dev)

## အရေးကြီးသော ဘာသာစကားဆိုင်ရာ ကန့်သတ်ချက်

ParaEncoder သည် မြန်မာဘာသာစကားအတွက် Zawgyi → Unicode ပြောင်းလဲရန် အဓိက ရည်ရွယ်ပါသည်။ ရှမ်း၊ မွန်၊ ကရင်၊ ပိုးကရင်နှင့် အခြား မြန်မာအက္ခရာစနစ် အသုံးပြုသည့် ဘာသာစကားများကို အပြည့်အဝ ပံ့ပိုးနိုင်ခြင်း မရှိသေးပါ။ ဆက်လက်ဖွံ့ဖြိုးလျက်ရှိပြီး ပံ့ပိုးမှု တိုးတက်လာစေရန် ကြိုးစားနေပါသည်။ မသေချာသော စာသားကို အတင်းပြောင်းခြင်း မပြုဘဲ ကိုယ်တိုင်စစ်ဆေးရန် သတိပေးပါမည်။

## Privacy

> [!CAUTION]
> ParaEncoder ကို local တွင် အသုံးပြုပါက conversion အတွင်း telemetry မပို့ပါ၊ ဖိုင်နှင့် စာသားကို server ဆီ မတင်ပါ။ သို့သော် ParaEncoder ကို အသုံးပြုသည့် အခြား website သို့မဟုတ် hosted API များက data သိမ်းဆည်းနိုင်ပါသည်။ **အရေးကြီးသော Office စာရွက်စာတမ်းများကို website/server ပေါ်သို့ upload မလုပ်ဘဲ local တွင် pip install လုပ်ပြီး အသုံးပြုပါ။**

## Install နှင့် အသုံးပြုနည်း

~~~sh
pip install paraencoder
~~~

Word၊ Excel၊ ODT၊ translation verification နှင့် REST API ပါ အားလုံးသုံးရန်:

~~~sh
pip install "paraencoder[all]"
para
~~~

1. Command-line mode
2. Guided interactive mode (default)

Guided mode တွင် နံပါတ်ဖြင့် ရွေးချယ်နိုင်ပြီး F နှိပ်၍ ဖိုင်များကို ကြည့်ရှုရွေးချယ်နိုင်ပါသည်။ မပြောင်းမီ preview ကြည့်ပြီး သီးခြား output file ရွေးချယ်နိုင်ပါသည်။

## အဓိက Features

- Zawgyi၊ Unicode နှင့် မသေချာသော စာသား ခွဲခြားသတ်မှတ်မှု။
- Zawgyi သာ Unicode သို့ ပြောင်းလဲပေးခြင်း။
- Plain text၊ CSV၊ TSV၊ PO၊ JSON၊ XML၊ XLIFF၊ YAML နှင့် JavaScript စစ်ဆေးမှု။
- Word .docx၊ Excel .xlsx/.xlsm နှင့် ODT ဖိုင်များ။
- Preview/Dry-run၊ folder တစ်ခုလုံး Batch Conversion နှင့် JSON report။
- Unicode ရှိပြီးသားစာ၊ မြန်မာစာမပါသောဖိုင်နှင့် မသေချာသော တိုင်းရင်းသားစာကို report တွင် သီးခြားပြသမှု။
- Python API နှင့် local REST API။

## CLI ဥပမာ

~~~sh
para verify --input locale.po
para preview --input input.docx
para convert --input input.docx --output output.docx
para batch --input ./documents --recursive --dry-run
para batch --input ./documents --output ./converted --recursive
para serve --port 8000
~~~

## Documentation

- [မြန်မာ အသုံးပြုနည်း](docs/USER_GUIDE.my.md) · [English](docs/USER_GUIDE.md)
- [မြန်မာ Python နှင့် REST API လမ်းညွှန်](docs/API.my.md) · [English](docs/API.md)
- [Changelog](CHANGELOG.md)
- [Bug report / feature request](https://github.com/laiteichozah/ParaEncoder/issues)

## ပံ့ပိုးမှု

ParaEncoder ကို အခမဲ့ အသုံးပြုနိုင်ပါသည်။ လှူဒါန်းလိုပါက [Buy Me a Coffee](https://buymeacoffee.com/laitei) မှတစ်ဆင့် ပံ့ပိုးနိုင်ပါသည်။

<a href="https://buymeacoffee.com/laitei"><img src="docs/assets/support-qr.png" width="184" alt="ပံ့ပိုးလိုပါက QR Scan ဖတ်ပါ"></a>

**License:** MIT


## v0.2.3 Office ဖိုင်ပြောင်းလဲမှု ပြင်ဆင်ချက်

Word (.docx)၊ Excel (.xlsx/.xlsm) နှင့် ODT ဖိုင်များတွင် သတ်မှတ်ထားသော Zawgyi font ကို စာသား encoding စစ်ဆေးရာတွင် ထပ်ဆင့်အချက်အလက်အဖြစ် သုံးထားပါသည်။ ပြောင်းပြီးသော legacy font နေရာများတွင် Noto Sans Myanmar Unicode font ကို သတ်မှတ်ပေးပါသည်။ Font သည် encoding အတိအကျကို အမြဲမဖော်ပြနိုင်ပါ။ သို့ဖြစ်၍ ရောနှောနေသောစာသားနှင့် တိုင်းရင်းသားစာများကို preview ကြည့်ပြီး ကိုယ်တိုင်ပြန်လည်စစ်ဆေးပါ။

Word နှင့် ODT တွင် XML စာသားနှင့် font/style အချက်အလက်များကိုသာ ပြင်ဆင်၍ မသက်ဆိုင်သော ဖိုင်အပိုင်းများကို မူရင်းအတိုင်း ထိန်းသိမ်းထားပါသည်။ Excel တွင် formula များကို မပြောင်းဘဲ cell font နှင့် ပုံစံများကို ထိန်းသိမ်းပါသည်။ စာကြောင်းအရှည်၊ font နှင့် စာမျက်နှာအကွာအဝေး အနည်းငယ်ကွာနိုင်ပါသည်။ ရှုပ်ထွေးသော embedded object နှင့် VBA macro များကို အသုံးမပြုမီ သီးခြားစစ်ဆေးပါ။

Termux တွင် lxml ကို compile လုပ်နေပါက:

```bash
pkg install python-lxml
pip install --upgrade "paraencoder[office]"
```

Office မလိုလျှင် `pip install --upgrade paraencoder` သုံးပါ။ REST API ပါသည့် `[all]` extras တွင် Android/Termux အတွက် Rust build လိုအပ်နိုင်ပါသည်။ လိုသော extras ကိုသာ ရွေးပါ။

[စမ်းသပ်ထားသော ဖိုင်အမျိုးအစားများနှင့် ကန့်သတ်ချက်များ](docs/FORMAT_TESTS.md)

### ထုတ်ဖိုင်အမည်နှင့် လုံခြုံရေး (v0.2.4)

Word ဖိုင်အတွက် `report_unicode` ဟုသာ ရိုက်ပါက `.docx` ကို အလိုအလျောက် ထည့်ပေးပါမည်။ Guided mode တွင် အမည်သက်သက် ထည့်ပါက မူရင်းဖိုင်ရှိရာ folder ထဲတွင် သိမ်းပါမည်။ Office ဖိုင်အမျိုးအစား မှားနေပါက သတိပေးပါမည်။ ရှိပြီးသား output ဖိုင်ကို အစားထိုးရန် Yes/No မေးပြီး No ကို ပုံသေထားပါသည်။ CLI script များတွင် `--overwrite`၊ Python API တွင် `overwrite=True` ဖြင့်သာ အစားထိုးနိုင်ပါသည်။ မူရင်းဖိုင်ကို မည်သည့်အခါမျှ အစားမထိုးပါ။ Batch conversion သည် ရှိပြီးသားဖိုင်များကို ဆက်လက်ကျော်သွားပါမည်။ Privacy notice ကို terminal တွင် အနီရောင်ဘောင်ဖြင့် ပြသပြီး စာသားကို ပုံမှန်အရောင်ဖြင့် ထားပါသည်။

ParaEncoder စတင်ဖွင့်သည့်အခါ QR code အောက်နှင့် `para --help` တွင် နှိပ်နိုင်သော link များ ပြသပါသည်။ ထောက်ပံ့မှုမရှိသော terminal တွင် URL အပြည့်အစုံကို ပြသပါသည်။ Terminal hyperlink ကို ပိတ်ရန် `PARA_HYPERLINKS=0` သတ်မှတ်နိုင်ပါသည်။ ထောက်ပံ့သည့် terminal တွင် `PARA_HYPERLINKS=1` ဖြင့် ဖွင့်နိုင်ပါသည်။ Website များကို အလိုအလျောက် ဖွင့်မည်မဟုတ်ပါ။

### Interactive interface

အသုံးပြုသည့် mode နှစ်ခုတွင် ခေါင်းစဉ်များ၊ ရွေးချယ်ရန် နံပါတ်များနှင့် သတိပေးချက်များကို အရောင်ခွဲ၍ ရှင်းလင်းစွာ ပြသပါသည်။ Guided mode သည် စစ်ဆေးမှုရလဒ်ကို ဖတ်ရလွယ်သောပုံစံဖြင့် ပြသပြီး JSON report ကိုလည်း သိမ်းနိုင်ပါသည်။ Guided mode တွင် **8** ကို ရွေး၍ Help ကြည့်နိုင်ပြီး Command-line mode တွင် `help`၊ `help convert` သို့မဟုတ် `--help` ရိုက်နိုင်ပါသည်။ `NO_COLOR=1` ဖြင့် အရောင်များကို ပိတ်နိုင်ပါသည်။

စတင်ဖွင့်သည့်အခါ လိုအပ်သည့် package များ ရှိ/မရှိကို စက်တွင်း၌သာ စစ်ဆေးဖော်ပြပါသည်။ Usage menu တွင် **3**၊ Guided mode တွင် **9** ကို ရွေးနိုင်ပါသည်။ Command-line mode တွင် `about`၊ `deps` သို့မဟုတ် `install office` (`core`၊ `verify`၊ `api`) ရိုက်နိုင်ပါသည်။ Yes ဖြင့် အတည်ပြုမှသာ pip install လုပ်ပါမည်။ စတင်ဖွင့်သည့်အခါ အလိုအလျောက် မတင်ပါ။

Interactive prompt တစ်ခုခုတွင် `Q`၊ `quit` သို့မဟုတ် `exit` ရိုက်ပြီး Enter နှိပ်ပါ။ ထွက်မည်လား Yes/No မေးမည်ဖြစ်ပြီး No ကို ပုံသေထားပါသည်။ No ရွေးပါက လက်ရှိ prompt သို့ ပြန်သွားပါမည်။

### PowerPoint၊ Unicode အရည်အသွေး စစ်ဆေးမှုနှင့် Local History

`para convert --input slides.pptx --output slides_unicode` ဖြင့် PowerPoint slide များရှိ စာသား၊ ဇယား၊ text box များနှင့် speaker notes ကို ပြောင်းလဲနိုင်ပါသည်။ ပုံများ၊ ဇယားအချက်အလက် chart နှင့် မသက်ဆိုင်သော ဖိုင်အပိုင်းများကို ထိန်းထားပါသည်။ Master/theme font၊ SmartArt၊ field နှင့် embedded chart စာသားများအတွက် အပြည့်အဝ အာမခံမထားပါ။ ဖိုင်ကို ကိုယ်တိုင်ပြန်ကြည့်ပါ။

`para quality --input slides_unicode.pptx` သည် ဇော်ဂျီကျန်ရှိမှု၊ မသေချာသောစာသားနှင့် စစ်ဆေးနိုင်သော format syntax ကို ဖော်ပြပါသည်။ REST API တွင် `/api/v1/quality` ကို ဖိုင်တင်၍ စစ်ဆေးနိုင်ပါသည်။ ပြောင်းလဲမှု၏ စာလုံးပေါင်း၊ အဓိပ္ပာယ်နှင့် layout မှန်ကန်မှုကို အပြည့်အဝ အာမခံခြင်း မဟုတ်ပါ။

`para history enable` ဖြင့်သာ စက်တွင်းမှတ်တမ်းဖွင့်နိုင်ပါသည်။ ဖိုင်အမည်၊ အချိန်နှင့် quality status (အများဆုံး မှတ်တမ်း ၂၀၀) ကိုသာ သိမ်းပါသည်။ ဖိုင်လမ်းကြောင်းအပြည့်၊ စာသားနှင့် telemetry မသိမ်း/မပို့ပါ။ `para history show`၊ `disable`၊ `clear` ဖြင့် စီမံနိုင်ပါသည်။ Guided mode တွင် 10 နှင့် 11 ကို အသုံးပြုနိုင်ပါသည်။

### Manual Review Report

`para review --input converted.docx --report review.json` ဖြင့် မသေချာသော စာသားများကို မူရင်းဖိုင် မပြောင်းလဲဘဲ နေရာအတိအကျ ဖော်ပြနိုင်ပါသည်။ Excel တွင် sheet/cell၊ PowerPoint တွင် slide အစဉ်အမှန်နှင့် notes၊ Word/ODT တွင် paragraph နှင့် စာသားအပိုင်း၊ စာသားဖိုင်များတွင် line/column ကို ပြပါသည်။ Word စာမျက်နှာနံပါတ်မှာ viewer အလိုက် ကွာနိုင်၍ မခန့်မှန်းပါ။ ပုံသေအားဖြင့် စာသားအကြောင်းအရာ မပါပါ။ ကိုယ်တိုင် `--show-text` ရွေးမှသာ စာနမူနာ ပါပါသည်။ Guided mode တွင် 12၊ REST API တွင် `/api/v1/review` ကို အသုံးပြုနိုင်ပါသည်။ အများဆုံး finding ၅၀၀ ကို စာရင်းပြပြီး အားလုံးကို ရေတွက်ပါသည်။ မသေချာသော တိုင်းရင်းသားစာများကို အတင်းမပြောင်းပါနှင့်။
