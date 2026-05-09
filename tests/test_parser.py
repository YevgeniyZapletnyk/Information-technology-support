import json

from parser.log_parser import parse_log
from reports.report_generator import save_report
import pytest

def test_parse():
    df = parse_log("data/sample_log.txt")
    assert not df.empty

def test_empty_file():
    with pytest.raises(Exception):
        parse_log("data/empty.txt")


def test_save_report_json(tmp_path):
    df = parse_log("data/sample_log.txt")
    report_path = tmp_path / "report.json"

    save_report(df, report_path)

    saved_data = json.loads(report_path.read_text(encoding="utf-8"))

    assert isinstance(saved_data, list)
    assert len(saved_data) == len(df)
    assert saved_data[0]["date"] == df.iloc[0]["date"]
    assert saved_data[0]["level"] == df.iloc[0]["level"]
