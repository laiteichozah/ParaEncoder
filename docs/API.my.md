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
pip install "paraencoder[all]"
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
