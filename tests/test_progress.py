import io
import json
from unittest.mock import patch

import pytest

from para.batch import batch_convert, preview_file
from para.cli import main
from para.io import convert_file
from para.progress import ProgressDisplay


class FakeTTY(io.StringIO):
    def isatty(self):
        return True


def test_batch_progress_counts_every_processed_file(tmp_path):
    source = tmp_path / "input"
    source.mkdir()
    (source / "a.txt").write_text("ေတာင္", encoding="utf8")
    (source / "b.bin").write_bytes(b"\x00")
    (source / "c.txt").write_text("မြန်မာစာ", encoding="utf8")
    (source / "d.txt").write_bytes(b"\xff")  # invalid UTF-8: failed
    (source / "sub").mkdir()
    out = tmp_path / "out"
    out.mkdir()
    (out / "c.txt").write_text("existing", encoding="utf8")
    events = []
    report = batch_convert(str(source), str(out), recursive=True,
                           progress=lambda *args: events.append(args))
    assert report["converted"] == 1 and report["failed"] == 1 and report["skipped"] == 2
    assert events[0] == (0, None, "Finding files")
    assert events[1] == (0, 4, "Ready")
    assert events[-1] == (4, 4, "Failed")
    for done, total, _ in events[1:]:
        assert total == 4 and 0 <= done <= total
    assert [event[0] for event in events[1:]] == sorted(event[0] for event in events[1:])
    assert ("Checking Unicode quality" in [event[2] for event in events])
    assert (out / "a.txt").read_text(encoding="utf8") == "တောင်"
    assert (out / "c.txt").read_text() == "existing"


def test_empty_batch_has_no_fake_percent(tmp_path):
    stream = FakeTTY()
    with ProgressDisplay("Batch", stream=stream) as progress:
        result = batch_convert(str(tmp_path), dry_run=True, progress=progress.batch)
    assert result["files"] == []
    assert "0/0 (no files)" in stream.getvalue()
    assert "%" not in stream.getvalue()


def test_real_stages_no_percent_for_single_document(tmp_path):
    source = tmp_path / "text.txt"
    source.write_text("ေတာင္", encoding="utf8")
    stream = FakeTTY()
    with ProgressDisplay("Conversion", stream=stream) as progress:
        assert convert_file(input_path=str(source), output_path=str(tmp_path / "out.txt"),
                            progress=progress.phase) == "တောင်"
    value = stream.getvalue()
    for stage in ("Reading text", "Converting text", "Writing converted output", "Finished"):
        assert stage in value
    assert "%" not in value
    assert value.endswith("\n")


def test_preview_stages_and_no_output_mutation(tmp_path):
    source = tmp_path / "text.txt"
    source.write_text("ေတာင္", encoding="utf8")
    events = []
    result = preview_file(str(source), progress=events.append)
    assert events == ["Checking input", "Reading text", "Analyzing text"]
    assert result["changed_units"] == 1
    assert source.read_text(encoding="utf8") == "ေတာင္"


def test_progress_in_tty_and_no_progress_on_redirect():
    stream = FakeTTY()
    with ProgressDisplay("Batch", stream=stream) as progress:
        progress.batch(0, 2, "Reading")
        progress.batch(1, 2, "Skipped")
        progress.batch(2, 2, "Converted")
    value = stream.getvalue()
    assert "0/2 processed (0%)" in value
    assert "1/2 processed (50%)" in value
    assert "2/2 processed (100%)" in value
    assert "#" in value and "-" in value
    assert value.endswith("\n")
    output = io.StringIO()
    with ProgressDisplay("Batch", stream=output) as progress:
        progress.batch(1, 2, "Skipped")
    assert output.getvalue() == ""


def test_progress_exception_not_reported_as_finished():
    stream = FakeTTY()
    with pytest.raises(ValueError):
        with ProgressDisplay("Conversion", stream=stream) as progress:
            progress.phase("Reading text")
            raise ValueError("invalid source")
    assert "Stopped" in stream.getvalue()
    assert "Finished" not in stream.getvalue()
    assert stream.getvalue().endswith("\n")


def test_cli_progress_stderr_stdout_stays_exact(tmp_path, capsys):
    source = tmp_path / "text.txt"
    source.write_text("ေတာင္", encoding="utf8")
    with patch("sys.stderr", FakeTTY()) as err:
        assert main(["convert", "--input", str(source)]) == 0
        assert "Conversion:" in err.getvalue()
        assert "Converting text" in err.getvalue()
    assert capsys.readouterr().out == "တောင်"
    report = tmp_path / "review.json"
    with patch("sys.stderr", FakeTTY()):
        assert main(["preview", "--input", str(source), "--report", str(report)]) == 0
    assert json.loads(capsys.readouterr().out) == json.loads(report.read_text())


def test_guided_progress_stderr_and_safe_output(tmp_path, capsys):
    source = tmp_path / "in.txt"
    source.write_text("ေတာင္", encoding="utf8")
    out = tmp_path / "out.txt"
    with patch("sys.stderr", FakeTTY()) as err, patch("builtins.input", side_effect=[
        "2", "1", str(source), "2", "n", "n", "y", str(out), "0", "0"
    ]):
        assert main([]) == 0
        value = err.getvalue()
        assert "Preview:" in value and "Conversion:" in value
        assert "Checking Unicode quality" in value
    assert out.read_text(encoding="utf8") == "တောင်"
    assert source.read_text(encoding="utf8") == "ေတာင္"
    assert "Conversion complete" in capsys.readouterr().out
