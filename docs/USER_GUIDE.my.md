# ParaEncoder အသုံးပြုသူ လမ်းညွှန်

[English](USER_GUIDE.md) | [မြန်မာ README](../README.my.md)

## ၁။ Install လုပ်ခြင်း

Python 3.9 နှင့်အထက် လိုအပ်ပါသည်။

~~~sh
pip install paraencoder
~~~

Office ဖိုင်များ စနစ်တကျ ပြောင်းလိုပါက:

~~~sh
pip install "paraencoder[office]"
~~~

Translation file parser နှင့် REST API အပါအဝင် GUI မပါသော optional tools အားလုံးအတွက် `pip install "paraencoder[all]"` ကို အသုံးပြုပါ။

Windows/Linux Desktop GUI (Office/Verify ပါဝင်) အတွက်:

~~~sh
python -m pip install --upgrade "paraencoder[gui]"
para-gui
~~~

GUI နှင့် optional tools အားလုံးအတွက် `[all,gui]` သုံးပါ။ `[all]` တွင် Qt GUI မပါပါ။ Desktop ကို ပထမဆုံးဖွင့်ရာတွင် English သို့မဟုတ် မြန်မာဘာသာဖြင့် အသုံးပြုမှု စည်းကမ်းချက်များနှင့် ကိုယ်ရေးအချက်အလက် မူဝါဒကို ဖတ်ရှုသဘောတူမှ ဆက်သုံးနိုင်ပါမည်။ မူဝါဒဗားရှင်းကို စက်တွင်းသာ သိမ်းထားပြီး Help/About တွင် ပြန်ဖတ်နိုင်သည်။ CLI/API အတွက် မလိုပါ။

> [!CAUTION]
> အရေးကြီးသော Office ဖိုင်များကို အခြားသူ၏ website/server သို့ upload မလုပ်ပါနှင့်။ ParaEncoder ကို local တွင် အသုံးပြုပါ။ Zawgyi နှင့် တိုင်းရင်းသား Unicode တို့ code point များ ထပ်နိုင်သောကြောင့် မသေချာသော စာလုံးများကို ကိုယ်တိုင်စစ်ဆေးပါ။

## ၂။ Guided Mode

para လို့ ရိုက်ပြီး 2 ကို ရွေးပါ။ Convert၊ Verify၊ Preview၊ Batch၊ pasted text နှင့် REST API အချက်အလက်များ ပါဝင်ပါသည်။ ဖိုင် path ရိုက်နိုင်သလို F နှိပ်၍ local ဖိုင် browser ဖြင့် ရွေးချယ်နိုင်ပါသည်။ Termux မှာ Downloads မတွေ့ရင် termux-setup-storage ခေါ်ပါ။

## ၃။ Verify နှင့် Preview

~~~sh
para verify --input messages.json
para preview --input document.docx --report preview.json
~~~

Report တွင် Myanmar စာမရှိခြင်း၊ Unicode ဖြစ်ပြီးသားခြင်း၊ Zawgyi တွေ့ခြင်း၊ မသေချာခြင်းတို့ကို ခွဲပြပါမည်။ PO/POT၊ JSON/ARB၊ XML/XLIFF/RESX၊ CSV/TSV၊ YAML၊ JS စစ်ဆေးနိုင်သော်လည်း parser မရှိပါက syntax check မရကြောင်း ပြသမည်။ ဘာသာပြန်ဆိုမှု အဓိပ္ပါယ်မှန်ကန်မှု စစ်ပေးခြင်းမဟုတ်ပါ။

## ၄။ Convert

~~~sh
para convert --input input.docx --output input_unicode.docx
~~~

Office ထုတ်ဖိုင်သည် မူရင်းနှင့် သီးခြားဖြစ်ရမည်။ Excel formula နှင့် sheet name မပြောင်းပါ။ .docm ကို macro မပျက်စေရန် မထောက်ပံ့ပါ။ ဖိုင်အရေးကြီးပါက backup ယူထားပါ။ --force သည် မှားပြောင်းနိုင်သဖြင့် Zawgyi ဖြစ်ကြောင်း သေချာမှ အသုံးပြုပါ။

## ၅။ Batch

~~~sh
para batch --input ./documents --recursive --dry-run --report preview.json
para batch --input ./documents --output ./converted --recursive --report result.json
~~~

မူရင်း folder ကို မပြောင်းပါ။ ရှိပြီးသား destination၊ မထောက်ပံ့သောဖိုင်နှင့် symlink များကို ကျော်သွားပါမည်။ Dry-run က output ဖိုင်များကို မထုတ်ပါ။

## ၆။ API

[Python API နှင့် local REST API လမ်းညွှန်](API.my.md) တွင် ဥပမာများ ပါရှိပါသည်။

[Bug report](https://github.com/laiteichozah/ParaEncoder/issues)


### Office font နှင့် Termux

သတ်မှတ်ထားသော Zawgyi font ကို encoding စစ်ဆေးရာတွင် အထောက်အထားတစ်ခုအဖြစ် သုံးပြီး ပြောင်းထားသောစာသားတွင် Pyidaungsu ရှိပါက ဦးစားပေးပြီး မရှိပါက စက်ထဲရှိ မြန်မာ Unicode font ကို ရွေးချယ်ပါသည်။ မူရင်းဖိုင်ကို သိမ်းထားပြီး preview ဖြင့် စစ်ဆေးပါ။ တိုင်းရင်းသားစာနှင့် မသေချာသောစာသားကို ကိုယ်တိုင်စစ်ဆေးပါ။ Termux တွင် `pkg install python-lxml` ပြီးမှ `pip install --upgrade "paraencoder[office]"` လုပ်နိုင်သည်။ REST API သီးသန့် optional ဖြစ်သည်။ [စမ်းသပ်ချက်များ](FORMAT_TESTS.md)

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

## v0.2.5 အသစ်ပါဝင်ချက်

ဖိုင်ကြီးများ လုပ်ဆောင်ရာတွင် လက်ရှိအဆင့်နှင့် activity indicator ကို terminal တွင် ပြသပါသည်။ Batch မှာ ပြီးစီး/ကျော်/မအောင်မြင်သော ဖိုင်အရေအတွက်ပေါ် အခြေခံ၍ ရာခိုင်နှုန်းအမှန်ကို ဖော်ပြပါသည်။ ဖိုင်တစ်ခုအတွင်း ပြီးစီးနှုန်းကို မခန့်မှန်းပါ။ JSON နှင့် redirected output တွင် animation မပါပါ။

LibreOffice Calc `.ods` နှင့် Impress `.odp` ဖိုင်များကို CLI၊ Guided Mode နှင့် REST API တို့တွင် `verify`၊ `quality`၊ `review` ဖြင့် မူရင်းဖိုင် မပြောင်းဘဲ စစ်ဆေးနိုင်ပါသည်။ XML အချက်အလက်ကိုသာ စစ်ဆေးပြီး formula နှင့် script များကို မ run ပါ။ ODS/ODP ကို convert/preview/batch convert မထောက်ပံ့သေးပါ။ အရင် extension ၇၂ မျိုးကို ပြောင်းနိုင်ဆဲဖြစ်ပါသည်။
