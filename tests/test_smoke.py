import signals


def test_version_is_non_empty_string():
    assert isinstance(signals.__version__, str)
    assert signals.__version__
