# ParaEncoder API မြန်မာလမ်းညွှန်

[English](API.md) | [မြန်မာ README](../README.my.md)

ParaEncoder တွင် Python program မှ import လုပ်သုံးနိုင်သော Python API နှင့် local HTTP REST API နှစ်မျိုး ရှိပါသည်။

## Python API

~~~python
from para import detect_encoding, zg_to_unicode
from para.verify import verify_file
from para.batch import preview_file

print(detect_encoding("ေတာင္"))
print(zg_to_unicode("ေတာင္"))
report = verify_file("locale.json")
preview = preview_file("document.docx")
~~~

Detection က zawgyi၊ unicode၊ unknown ဆိုပြီး ပြန်ပေးပါသည်။ မသေချာသော စာသားကို အတင်းမပြောင်းပါ။ Mixed text တွင် Zawgyi ဖြစ်ကြောင်း သေချာသော အပိုင်းများကိုသာ ပြောင်းနိုင်ပါသည်။ Normalize သည် လက်ရှိတွင် စာမပျက်စေရန် မူရင်းအတိုင်း ပြန်ပေးပါသည်။

## REST API စတင်ခြင်း

~~~sh
pip install "paraencoder[all]"  # GUI မပါသော optional tools အားလုံး
para serve --port 8000
~~~

Browser တွင် http://127.0.0.1:8000/docs ကို ဖွင့်ပါ။ API အားလုံးကို Swagger UI ဖြင့် စမ်းနိုင်ပါသည်။

| Method | Endpoint | လုပ်ဆောင်ချက် |
|---|---|---|
| GET | /api/v1/health | Version နှင့် status |
| POST | /api/v1/detect | စာသား encoding စစ်ခြင်း |
| POST | /api/v1/convert | Zawgyi စာသားကို Unicode ပြောင်းခြင်း |
| POST | /api/v1/verify | ဖိုင်အမျိုးအစား၊ syntax နှင့် encoding စစ်ခြင်း |
| POST | /api/v1/preview | ဖိုင်မပြောင်းမီ preview report |
| POST | /api/v1/convert-file | Plain text / Office ဖိုင်အသစ် download |

## ဥပမာ

~~~sh
curl -X POST http://127.0.0.1:8000/api/v1/convert \\
  -H 'Content-Type: application/json' \\
  -d '{"text":"ေတာင္"}'
~~~

JSON response တွင် text၊ changed၊ encoding၊ script-run counts၊ privacy notice ပါမည်။

~~~sh
curl -F 'file=@locale.xlf' http://127.0.0.1:8000/api/v1/verify
curl -F 'file=@document.docx' http://127.0.0.1:8000/api/v1/preview
curl -F 'file=@document.docx' http://127.0.0.1:8000/api/v1/convert-file -o document_unicode.docx
~~~

> [!CAUTION]
> REST API သည် default localhost သာ ဖြစ်ပါသည်။ Public internet သို့ ဖွင့်ရန် authentication၊ HTTPS နှင့် လုံခြုံသော server policy လိုအပ်ပါသည်။ Sensitive Office ဖိုင်ကို third-party server ဆီ မပို့ဘဲ local CLI အသုံးပြုပါ။ ParaEncoder တွင် telemetry မပါသော်လည်း hosting provider က request များကို log သိမ်းနိုင်ပါသည်။

ဖိုင်အရွယ်အစား 5 MiB၊ စာသား အက္ခရာ 100,000 နှင့် Office archive ဖြန့်ပြီး 50 MiB ကန့်သတ်ချက်ရှိပါသည်။ ယာယီဖိုင်များကို request ပြီးနောက် ဖျက်ပေးပါသည်။ Structured translation files များ REST API တွင် verify/preview ရနိုင်ပြီး code/keys မပျက်စေရန် raw file conversion မပေးသေးပါ။

### ထုတ်ဖိုင်အမည် (v0.2.4)

`from para.io import convert_file`

`convert_file(input_path="document.docx", output_path="converted")` ဖြင့် `converted.docx` ကို သိမ်းနိုင်ပါသည်။ ရှိပြီးသား output ကို `overwrite=True` သတ်မှတ်မှသာ အစားထိုးနိုင်ပါသည်။ မူရင်းဖိုင်ကို အစားမထိုးပါ။ REST API ဖိုင်များကို ယာယီ folder တွင်သာ လုပ်ဆောင်ပါသည်။

### PowerPoint၊ Unicode အရည်အသွေး စစ်ဆေးမှုနှင့် Local History

`para convert --input slides.pptx --output slides_unicode` ဖြင့် PowerPoint slide များရှိ စာသား၊ ဇယား၊ text box များနှင့် speaker notes ကို ပြောင်းလဲနိုင်ပါသည်။ ပုံများ၊ ဇယားအချက်အလက် chart နှင့် မသက်ဆိုင်သော ဖိုင်အပိုင်းများကို ထိန်းထားပါသည်။ Master/theme font၊ SmartArt၊ field နှင့် embedded chart စာသားများအတွက် အပြည့်အဝ အာမခံမထားပါ။ ဖိုင်ကို ကိုယ်တိုင်ပြန်ကြည့်ပါ။

`para quality --input slides_unicode.pptx` သည် ဇော်ဂျီကျန်ရှိမှု၊ မသေချာသောစာသားနှင့် စစ်ဆေးနိုင်သော format syntax ကို ဖော်ပြပါသည်။ REST API တွင် `/api/v1/quality` ကို ဖိုင်တင်၍ စစ်ဆေးနိုင်ပါသည်။ ပြောင်းလဲမှု၏ စာလုံးပေါင်း၊ အဓိပ္ပာယ်နှင့် layout မှန်ကန်မှုကို အပြည့်အဝ အာမခံခြင်း မဟုတ်ပါ။

`para history enable` ဖြင့်သာ စက်တွင်းမှတ်တမ်းဖွင့်နိုင်ပါသည်။ ဖိုင်အမည်၊ အချိန်နှင့် quality status (အများဆုံး မှတ်တမ်း ၂၀၀) ကိုသာ သိမ်းပါသည်။ ဖိုင်လမ်းကြောင်းအပြည့်၊ စာသားနှင့် telemetry မသိမ်း/မပို့ပါ။ `para history show`၊ `disable`၊ `clear` ဖြင့် စီမံနိုင်ပါသည်။ Guided mode တွင် 10 နှင့် 11 ကို အသုံးပြုနိုင်ပါသည်။

### Manual Review Report

`para review --input converted.docx --report review.json` ဖြင့် မသေချာသော စာသားများကို မူရင်းဖိုင် မပြောင်းလဲဘဲ နေရာအတိအကျ ဖော်ပြနိုင်ပါသည်။ Excel တွင် sheet/cell၊ PowerPoint တွင် slide အစဉ်အမှန်နှင့် notes၊ Word/ODT တွင် paragraph နှင့် စာသားအပိုင်း၊ စာသားဖိုင်များတွင် line/column ကို ပြပါသည်။ Word စာမျက်နှာနံပါတ်မှာ viewer အလိုက် ကွာနိုင်၍ မခန့်မှန်းပါ။ ပုံသေအားဖြင့် စာသားအကြောင်းအရာ မပါပါ။ ကိုယ်တိုင် `--show-text` ရွေးမှသာ စာနမူနာ ပါပါသည်။ Guided mode တွင် 12၊ REST API တွင် `/api/v1/review` ကို အသုံးပြုနိုင်ပါသည်။ အများဆုံး finding ၅၀၀ ကို စာရင်းပြပြီး အားလုံးကို ရေတွက်ပါသည်။ မသေချာသော တိုင်းရင်းသားစာများကို အတင်းမပြောင်းပါနှင့်။

## v0.2.5 အသစ်ပါဝင်ချက်

ဖိုင်ကြီးများ လုပ်ဆောင်ရာတွင် လက်ရှိအဆင့်နှင့် activity indicator ကို terminal တွင် ပြသပါသည်။ Batch မှာ ပြီးစီး/ကျော်/မအောင်မြင်သော ဖိုင်အရေအတွက်ပေါ် အခြေခံ၍ ရာခိုင်နှုန်းအမှန်ကို ဖော်ပြပါသည်။ ဖိုင်တစ်ခုအတွင်း ပြီးစီးနှုန်းကို မခန့်မှန်းပါ။ JSON နှင့် redirected output တွင် animation မပါပါ။

LibreOffice Calc `.ods` နှင့် Impress `.odp` ဖိုင်များကို CLI၊ Guided Mode နှင့် REST API တို့တွင် `verify`၊ `quality`၊ `review` ဖြင့် မူရင်းဖိုင် မပြောင်းဘဲ စစ်ဆေးနိုင်ပါသည်။ XML အချက်အလက်ကိုသာ စစ်ဆေးပြီး formula နှင့် script များကို မ run ပါ။ ODS/ODP ကို convert/preview/batch convert မထောက်ပံ့သေးပါ။ အရင် extension ၇၂ မျိုးကို ပြောင်းနိုင်ဆဲဖြစ်ပါသည်။
