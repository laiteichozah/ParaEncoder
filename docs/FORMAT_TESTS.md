# ParaEncoder 0.2.5 verification / စမ်းသပ်ချက်

## Results

256 automated tests passed with the Office, verify and API extras installed.

- All 72 advertised extensions receive a representative fixture check: 67 UTF-8 text extensions plus DOCX, XLSX, XLSM, ODT and PPTX. The tests compare the source bytes before and after, and compare converted text fixtures to expected output.
- DOCX: tested direct/inherited legacy font metadata, preserved Unicode/Shan, nested tables, image + text in one run, fields, line breaks, headers, ZIP package entries and font-only batch conversion.
- XLSX/XLSM: tested cell fonts, bold, fill, formulas, chart and unchanged input. The XLSM fixture is macro-free; real VBA macros were NOT independently validated.
- ODT: tested legacy named style, nested spans, table text and package part preservation.
- Translation resources: read-only parser validation and conversion fixture checks for JSON/ARB, XML/XLIFF/SDLXLIFF, RESX, TMX, TBX, PO/POT, CSV/TSV, YAML and JavaScript; Qt TS is verified separately. The parser is not a schema/translation-meaning validator. Other text formats have raw encoding smoke tests, not compiler validation.
- Original 5-page market-report DOCX: compared 92 font-tagged text runs to the ICU Burmese Zawgyi reference for intended legacy runs and verified preservation of the deliberately included Unicode/Shan runs; 0 mismatches for this sample, 47 paragraphs, 6 tables, 1 image before and after. Both PDFs contain 5 pages. Only word/document.xml changed in the DOCX archive.
- PPTX: tested slide text, tables, speaker notes, explicit legacy font migration, formatting, chart values and picture preservation; only slide and notes XML changed in the fixture. Inherited master/theme fonts, fields, SmartArt, embedded objects and chart data/labels are not guaranteed to convert.
- UTF-8 BOM and CRLF line endings are preserved.

## Text extensions (67)

adoc, arb, asc, bat, c, cfg, cjs, conf, cpp, cs, csv, eml, env, ftl, go, h, htm, html, ini, java, js, json, latex, lock, log, man, mbox, md, mediawiki, mjs, nfo, note, org, php, po, pot, properties, ps1, py, rb, readme, resx, rs, rst, sdlxliff, sh, sql, srt, strings, sub, tbx, tex, texi, text, tmx, toml, ts, tsv, txt, vtt, wiki, xhtml, xlf, xliff, xml, yaml, yml.

- Mixed batch regression: six convertible files in dry-run; real batch converted five, copied one unchanged, skipped unsupported and existing output, zero failures; original inputs stayed byte-identical. Manual review locations verified for text, Word, Excel, ODT and reordered PowerPoint slides.

- v0.2.5: real batch progress and single-file stage indicators; ODS/ODP native read-only verification, quality and manual review. Tested valid odfpy files, malformed archives, formula exclusion, original byte preservation and CLI/REST behavior. These two formats do not increase the conversion-extension count.

## Important limitations

The intended conversion target is Burmese (Myanmar language), not a general converter for all Myanmar-script languages. Font metadata is useful evidence, not absolute proof. Incorrectly labeled Unicode and ambiguous legacy text can still require manual review. Preview first and never force conversion on mixed-language content. Preserve original backups.

Converting code/text formats is raw text conversion, not a semantic transformation; identifiers, keys, executable code and localized strings require separate review. The verify action never rewrites the file. No promise is made that every valid document preserves identical line wrapping or complex embedded objects. PDF is an output for visual comparison, not an input format for ParaEncoder conversion.

## မြန်မာလို အကျဉ်းချုပ်

- လက်ရှိ ထောက်ပံ့ထားသည့် extension ၇၂ မျိုးစလုံးအတွက် နမူနာဖိုင်ဖြင့် စမ်းသပ်ထားပါသည် (စာသား ၆၇ မျိုး၊ ရုံးစာ ၅ မျိုး)။
- Word ဖိုင်၏ မူရင်းဇယား၊ ပုံ၊ header၊ field နှင့် formatting များကို စစ်ဆေးထားပြီး Excel formula၊ chart နှင့် ODT style/table များကို သီးခြားစမ်းထားပါသည်။
- မူရင်း ဈေးကွက်အစီရင်ခံစာ ၅ မျက်နှာတွင် စာသားအပိုင်း ၉၂ ခုကို သီးခြား ICU reference ဖြင့် တိုက်စစ်ပြီး ကိုက်ညီခဲ့ပါသည်။
- .xlsm နမူနာသည် macro မပါဝင်ပါ။ တကယ်ပါဝင်သော VBA macro များနှင့် အသုံးပြုသူ၏ ရှုပ်ထွေးသော မူရင်းဖိုင်ကို မပြောင်းမီ backup ပြုလုပ်ပြီး စစ်ပါ။
- PDF ကို စာမျက်နှာပုံစံ ယှဉ်ရန်သာ သုံးထားခြင်းဖြစ်ပါသည်။ PDF conversion နှင့် source-code syntax အားလုံးအတွက် အပြည့်အဝ အာမခံမထားပါ။ တိုင်းရင်းသားစာနှင့် မသေချာသောစာသားကို ကိုယ်တိုင်ပြန်စစ်ဆေးပါ။
