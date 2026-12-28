"""One representative UTF-8 text fixture for every advertised extension.
Raw conversion is not syntax-aware; structured verification tests separately
assert parser success where ParaEncoder implements it."""
import json,re
import pytest
from para.handlers import PLAIN_TEXT_EXTENSIONS, get_supported_extensions, is_supported
from para.io import convert_file
from para.verify import verify_file
Z="ေတာင္"; U="တောင်"; SHAN="ၵႂၢမ်း"
F={}
def register(exts,template):
    for ext in exts.split():
        F["."+ext]=template
register("txt text log asc nfo note readme","Sample: {z}\nUnicode: {u}\nOther: {s}\n")
register("md","## Heading\n\n- {z}\n- {u}\n- {s}\n")
register("rst","Heading\n=======\n\n* {z}\n* {u}\n* {s}\n")
register("html htm","<!DOCTYPE html><html><body><p>{z}</p><p>{u}</p><p>{s}</p></body></html>\n")
register("xhtml",'<html xmlns="http://www.w3.org/1999/xhtml"><body><p>{z}</p><p>{u}</p><p>{s}</p></body></html>\n')
register("xml",'<messages><text>{z}</text><text>{u}</text><text>{s}</text></messages>\n')
register("json arb",'{{"legacy":"{z}","unicode":"{u}","shan":"{s}"}}\n')
register("yaml yml","legacy: '{z}'\nunicode: '{u}'\nshan: '{s}'\n")
register("csv","id,value\nlegacy,\"{z}\"\nunicode,\"{u}\"\nshan,\"{s}\"\n")
register("tsv","id\tvalue\nlegacy\t{z}\nunicode\t{u}\nshan\t{s}\n")
register("tex latex","\\documentclass{{article}}\n\\begin{{document}}\n{z} {u} {s}\n\\end{{document}}\n")
register("adoc","= Heading\n\n* {z}\n* {u}\n* {s}\n")
register("org","* Heading\n- {z}\n- {u}\n- {s}\n")
register("wiki mediawiki","== Heading ==\n* {z}\n* {u}\n* {s}\n")
register("ini cfg conf","[messages]\nlegacy={z}\nunicode={u}\nshan={s}\n")
register("properties","legacy={z}\nunicode={u}\nshan={s}\n")
register("env","LEGACY='{z}'\nUNICODE='{u}'\nSHAN='{s}'\n")
register("toml lock",'legacy = "{z}"\nunicode = "{u}"\nshan = "{s}"\n')
register("py","legacy = '{z}'\nunicode = '{u}'\nshan = '{s}'\n")
register("js mjs cjs","const legacy = '{z}'; const unicode = '{u}'; const shan = '{s}';\n")
register("ts","const legacy: string = '{z}'; const unicode: string = '{u}'; const shan: string = '{s}';\n")
register("java",'class Messages {{ static String legacy="{z}", unicode="{u}", shan="{s}"; }}\n')
register("c cpp h",'const char *legacy="{z}", *unicode="{u}", *shan="{s}";\n')
register("cs",'class Messages {{ static string legacy="{z}", unicode="{u}", shan="{s}"; }}\n')
register("php","<?php $legacy='{z}'; $unicode='{u}'; $shan='{s}';\n")
register("rb","legacy = '{z}'\nunicode = '{u}'\nshan = '{s}'\n")
register("go",'package main\nvar legacy="{z}"\nvar unicode="{u}"\nvar shan="{s}"\n')
register("rs",'const LEGACY: &str="{z}";\nconst UNICODE: &str="{u}";\nconst SHAN: &str="{s}";\n')
register("sh","#!/bin/sh\nprintf '%s\\n' '{z}' '{u}' '{s}'\n")
register("bat","@echo off\necho {z}\necho {u}\necho {s}\n")
register("ps1","Write-Output '{z}', '{u}', '{s}'\n")
register("sql","INSERT INTO messages(value) VALUES ('{z}'), ('{u}'), ('{s}');\n")
register("srt","1\n00:00:00,000 --> 00:00:02,000\n{z}\n\n2\n00:00:02,000 --> 00:00:04,000\n{u} {s}\n")
register("vtt","WEBVTT\n\n00:00:00.000 --> 00:00:02.000\n{z}\n\n00:00:02.000 --> 00:00:04.000\n{u} {s}\n")
register("sub","{{0}}{{25}}{z}\n{{26}}{{50}}{u}|{s}\n")
register("po pot",'msgid "legacy"\nmsgstr "{z}"\n\nmsgid "unicode"\nmsgstr "{u}"\n\nmsgid "shan"\nmsgstr "{s}"\n')
register("texi","@chapter Example\n{z} {u} {s}\n")
register("man",".TH EXAMPLE 1\n.SH TEXT\n{z} {u} {s}\n")
register("eml","From: example@example.org\nTo: example@example.org\nSubject: Fixture\nContent-Type: text/plain; charset=UTF-8\n\n{z} {u} {s}\n")
register("mbox","From example@example.org Thu Jan  1 00:00:00 2026\nSubject: Fixture\nContent-Type: text/plain; charset=UTF-8\n\n{z} {u} {s}\n")
register("xlf xliff sdlxliff",'<xliff version="1.2"><file><body><trans-unit id="a"><source>English</source><target>{z}</target></trans-unit><trans-unit id="b"><source>English</source><target>{u} {s}</target></trans-unit></body></file></xliff>\n')
register("resx",'<root><data name="legacy"><value>{z}</value></data><data name="modern"><value>{u} {s}</value></data></root>\n')
register("tmx",'<tmx version="1.4"><body><tu><tuv xml:lang="my"><seg>{z} {u} {s}</seg></tuv></tu></body></tmx>\n')
register("tbx",'<tbx><text><body><conceptEntry id="a"><langSec xml:lang="my"><termSec><term>{z} {u} {s}</term></termSec></langSec></conceptEntry></body></text></tbx>\n')
register("strings",'"legacy"="{z}";\n"unicode"="{u}";\n"shan"="{s}";\n')
register("ftl","legacy = {z}\nunicode = {u}\nshan = {s}\n")
assert set(F)==PLAIN_TEXT_EXTENSIONS, (set(F)-PLAIN_TEXT_EXTENSIONS, PLAIN_TEXT_EXTENSIONS-set(F))

@pytest.mark.parametrize("suffix",sorted(F))
def test_text_format_exact_conversion(tmp_path,suffix):
    source=tmp_path/("input"+suffix);out=tmp_path/("output"+suffix)
    original=F[suffix].format(z=Z,u=U,s=SHAN).encode("utf-8")
    expected=F[suffix].format(z=U,u=U,s=SHAN).encode("utf-8")
    source.write_bytes(original)
    assert is_supported(source)
    convert_file(input_path=str(source),output_path=str(out))
    assert out.read_bytes()==expected
    assert source.read_bytes()==original
    r=verify_file(str(source))
    assert r["supported"] and r["syntax"]!="failed"
    assert source.read_bytes()==original

@pytest.mark.parametrize("suffix",[".json",".arb",".xml",".xlf",".xliff",".sdlxliff",".resx",".tmx",".tbx",".csv",".tsv",".po",".pot",".yaml",".yml",".js",".mjs",".cjs"])
def test_localization_parser_before_and_after(tmp_path,suffix):
    source=tmp_path/("input"+suffix);out=tmp_path/("output"+suffix)
    source.write_text(F[suffix].format(z=Z,u=U,s=SHAN),encoding="utf-8")
    before=source.read_bytes()
    r=verify_file(str(source));assert r["syntax"]=="passed" and r["zawgyi_runs"]==1
    convert_file(input_path=str(source),output_path=str(out))
    after=verify_file(str(out))
    assert after["syntax"]=="passed" and after["zawgyi_runs"]==0
    assert source.read_bytes()==before

def test_qt_ts_translation(tmp_path):
    source=tmp_path/"locale.ts"
    source.write_text(f'<TS language="my"><context><message><source>Hill</source><translation>{Z}</translation></message></context></TS>',encoding="utf-8")
    before=source.read_bytes()
    report=verify_file(str(source))
    assert report["syntax"]=="passed" and report["zawgyi_runs"]==1 and source.read_bytes()==before
def test_utf8_bom_crlf_preserved(tmp_path):
    src=tmp_path/"source.txt";dst=tmp_path/"out.txt"
    src.write_bytes(b"\xef\xbb\xbf"+(Z+"\r\n"+SHAN+"\r\n").encode())
    convert_file(input_path=str(src),output_path=str(dst))
    assert dst.read_bytes()==b"\xef\xbb\xbf"+(U+"\r\n"+SHAN+"\r\n").encode()
