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
