"""Bundled app-local fonts are never silently treated as system fonts."""
from para.bundled_fonts import font_assets
from para.fonts import FontInventory, resolve_font, save_font, saved_font
from para import fonts


def test_automatic_remains_system_preference(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    inventory = FontInventory(("Noto Sans Myanmar", "Arial"), ("Noto Sans Myanmar",), "test")
    assert "Myanmar Para Mono" in font_assets()
    assert resolve_font(inventory=inventory).myanmar == "Noto Sans Myanmar"
    empty = FontInventory((), (), "test")
    assert resolve_font(inventory=empty).source == "unverified fallback"


def test_explicit_bundled_family_preserves_preference(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    inventory = FontInventory(("Arial",), (), "test")
    monkeypatch.setattr(fonts, "discover_fonts", lambda: inventory)
    for family in font_assets():
        plan = resolve_font(family, strict=True)
        assert plan.myanmar == family
        assert "app-local use" in plan.warning
        assert "install it separately" in plan.warning
        save_font(family)
        assert saved_font() == family
        assert resolve_font().myanmar == family
        assert "app-local use" in resolve_font().warning
    save_font(None)
    assert saved_font() is None
    assert resolve_font().source == "unverified fallback"


def test_font_assets_are_read_only_package_paths():
    for family, path in font_assets().items():
        assert path.name.endswith(".ttf")
        assert path.is_file() and path.parent.name == "fonts"
        assert family != "Myanmar Text"


def test_force_docx_explicit_bundle_references_family(tmp_path, monkeypatch):
    import pytest
    docx = pytest.importorskip("docx")
    from para.io import convert_file
    from para.gui import execute
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path/"config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path/"data"))
    inventory = FontInventory(("Arial","Calibri"), (), "test inventory")
    monkeypatch.setattr(fonts, "discover_fonts", lambda: inventory)
    doc = docx.Document()
    para = doc.add_paragraph()
    para.add_run("မဂၤလာပါ").font.name = "Zawgyi-One"
    para.add_run(" English 123").font.name = "Calibri"
    source = tmp_path/"legacy.docx"
    doc.save(source)
    before = source.read_bytes()
    for i, family in enumerate(font_assets()):
        target=tmp_path/("converted-%s.docx" % i)
        save_font(family)
        result=execute("convert", {"source":str(source),"target":str(target),"force":True})
        after=docx.Document(target)
        assert after.paragraphs[0].text == "မင်္ဂလာပါ English 123"
        assert after.paragraphs[0].runs[0].font.name == family
        assert after.paragraphs[0].runs[-1].font.name == "Calibri"
        assert source.read_bytes() == before
        assert result["myanmar_font"]==family
        assert "app-local use" in result["font_warning"]
