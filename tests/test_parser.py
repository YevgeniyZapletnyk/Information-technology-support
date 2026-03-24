from parser.log_parser import parse_log

def test_parse():
    df = parse_log("data/sample_log.txt")
    assert not df.empty
