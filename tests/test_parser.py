from parser.log_parser import parse_log
import pytest

def test_parse():
    df = parse_log("data/sample_log.txt")
    assert not df.empty

def test_empty_file():
    with pytest.raises(Exception):
        parse_log("data/empty.txt")