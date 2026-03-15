from services.job_fetcher import _clean_html


def test_clean_html_strips_tags():
    raw = "<p>Hello <b>World</b></p>"
    assert _clean_html(raw) == "Hello World"


def test_clean_html_collapses_whitespace():
    raw = "<div>  Multiple   spaces   here  </div>"
    result = _clean_html(raw)
    assert "  " not in result


def test_clean_html_empty():
    assert _clean_html("") == ""
