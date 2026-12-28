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

Translation file parser နှင့် REST API အပါအဝင် အားလုံးသုံးလိုပါက pip install "paraencoder[all]" ကို အသုံးပြုပါ။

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

သတ်မှတ်ထားသော Zawgyi font ကို encoding စစ်ဆေးရာတွင် အထောက်အထားတစ်ခုအဖြစ် သုံးပြီး ပြောင်းထားသောစာသားတွင် Noto Sans Myanmar font သတ်မှတ်ပါသည်။ မူရင်းဖိုင်ကို သိမ်းထားပြီး preview ဖြင့် စစ်ဆေးပါ။ တိုင်းရင်းသားစာနှင့် မသေချာသောစာသားကို ကိုယ်တိုင်စစ်ဆေးပါ။ Termux တွင် `pkg install python-lxml` ပြီးမှ `pip install --upgrade "paraencoder[office]"` လုပ်နိုင်သည်။ REST API သီးသန့် optional ဖြစ်သည်။ [စမ်းသပ်ချက်များ](FORMAT_TESTS.md)
