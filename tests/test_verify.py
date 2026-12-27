import json
import shutil
import pytest
from para.verify import verify_file
from para.batch import preview_file

def test_no_myanmar(tmp_path):
    f=tmp_path/"en.json";f.write_text('{"hello":"Hello"}')
    r=verify_file(str(f));assert r["syntax"]=="passed"
    assert r["message"]=="No Myanmar text found; nothing to convert."

def test_unicode(tmp_path):
    f=tmp_path/"my.json";f.write_text(json.dumps({"hello":"မင်္ဂလာပါ"},ensure_ascii=False),encoding="utf-8")
    r=verify_file(str(f));assert r["message"]=="Already Unicode; no conversion needed."

def test_shan_warning(tmp_path):
    f=tmp_path/"shn.txt";f.write_text("ၵႂၢမ်း",encoding="utf-8")
    r=verify_file(str(f));assert r["unknown_runs"]==1 and "Shan" in r["message"]
    assert preview_file(str(f))["changed_units"]==0

def test_json_invalid_and_duplicate(tmp_path):
    f=tmp_path/"broken.arb";f.write_text('{"a":}')
    assert verify_file(str(f))["syntax"]=="failed"
    f.write_text('{"a":1,"a":2}')
    assert verify_file(str(f))["syntax"]=="failed"

def test_json_keys_not_scanned(tmp_path):
    f=tmp_path/"my.json";f.write_text(json.dumps({"ေတာင္":"hello"},ensure_ascii=False),encoding="utf-8")
    assert verify_file(str(f))["zawgyi_runs"]==0

def test_po_targets(tmp_path):
    pytest.importorskip("polib")
    f=tmp_path/"my.po";f.write_text('msgid "ေတာင္"\nmsgstr "တောင်"\n',encoding="utf-8")
    r=verify_file(str(f));assert r["syntax"]=="passed" and r["zawgyi_runs"]==0
    f.write_text('msgid "hello"\nmsgstr "ေတာင္"\n',encoding="utf-8")
    assert verify_file(str(f))["zawgyi_runs"]==1

def test_xliff_target(tmp_path):
    f=tmp_path/"my.xlf";f.write_text('<xliff version="1.2"><file><body><trans-unit id="t"><source>ေတာင္</source><target>မင်္ဂလာပါ</target></trans-unit></body></file></xliff>',encoding="utf-8")
    r=verify_file(str(f));assert r["syntax"]=="passed" and r["zawgyi_runs"]==0 and r["unicode_runs"]==1
    f.write_text("<xliff>");assert verify_file(str(f))["syntax"]=="failed"

def test_xml_external_declaration_rejected(tmp_path):
    f=tmp_path/"data.xml";f.write_text('<!DOCTYPE a [<!ENTITY x SYSTEM "file:///etc/passwd">]><a>&x;</a>')
    assert verify_file(str(f))["syntax"]=="failed"

def test_csv_tsv(tmp_path):
    f=tmp_path/"my.csv";f.write_text('key,value\nhello,ေတာင္\n',encoding="utf-8")
    r=verify_file(str(f));assert r["syntax"]=="passed" and r["zawgyi_runs"]==1
    f=tmp_path/"my.tsv";f.write_text("key\tvalue\nhello\tမင်္ဂလာပါ",encoding="utf-8")
    assert verify_file(str(f))["unicode_runs"]==1

def test_yaml_safe(tmp_path):
    pytest.importorskip("yaml")
    f=tmp_path/"my.yaml";f.write_text("hello: ေတာင္",encoding="utf-8")
    assert verify_file(str(f))["zawgyi_runs"]==1
    f.write_text("!!python/object/apply:os.system ['echo forbidden']");assert verify_file(str(f))["syntax"]=="failed"

def test_js_parse_no_execution(tmp_path):
    if not shutil.which("node"):pytest.skip("Node not installed")
    f=tmp_path/"my.js"
    f.write_text("throw new Error('Never execute'); const msg='မင်္ဂလာပါ';",encoding="utf-8")
    r=verify_file(str(f));assert r["syntax"]=="passed" and r["unicode_runs"]==1
    f.write_text("const = ;");assert verify_file(str(f))["syntax"]=="failed"
