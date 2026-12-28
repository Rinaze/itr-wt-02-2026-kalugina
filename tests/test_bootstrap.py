import logging

import pytest

import bootstrap

LOG_ENV_VARS = ("LOG_TO_FILES", "LOG_TO_CONSOLE", "LOG_LEVEL")


def clear_log_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in LOG_ENV_VARS:
        monkeypatch.delenv(name, raising=False)


def use_tmp_logs(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    monkeypatch.setattr(bootstrap, "BASE_DIR", tmp_path)
    monkeypatch.setenv("LOG_TO_FILES", "1")
    clear_log_env(monkeypatch)
    monkeypatch.setenv("LOG_TO_FILES", "1")


@pytest.mark.parametrize("value", ["1", "true", "YES"])
def test_it_env_flag_returns_true(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    monkeypatch.setenv("TEST_FLAG", value)

    assert bootstrap.env_flag("TEST_FLAG") is True


@pytest.mark.parametrize("value", ["0", "", "off"])
def test_it_env_flag_returns_false(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    monkeypatch.setenv("TEST_FLAG", value)

    assert bootstrap.env_flag("TEST_FLAG") is False


def test_it_env_flag_returns_false_without_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TEST_FLAG", raising=False)

    assert bootstrap.env_flag("TEST_FLAG") is False


def test_it_build_logger_writes_info_and_error_to_separate_files(
    monkeypatch: pytest.MonkeyPatch, tmp_path
) -> None:
    use_tmp_logs(monkeypatch, tmp_path)

    logger = bootstrap.build_logger()
    logger.info("info message")
    logger.error("error message")

    blog_log = (tmp_path / "logs" / "blog.log").read_text(encoding="utf-8")
    error_log = (tmp_path / "logs" / "blog.error.log").read_text(encoding="utf-8")

    assert "info message" in blog_log
    assert "error message" not in blog_log
    assert "error message" in error_log

    for handler in logger.handlers:
        handler.close()


def test_it_build_logger_uses_null_handler_without_flags(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    clear_log_env(monkeypatch)

    logger = bootstrap.build_logger()

    assert len(logger.handlers) == 1
    assert isinstance(logger.handlers[0], logging.NullHandler)


def test_it_build_logger_respects_log_level(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    use_tmp_logs(monkeypatch, tmp_path)
    monkeypatch.setenv("LOG_LEVEL", "warning")

    logger = bootstrap.build_logger()
    logger.info("info message")
    logger.error("error message")

    blog_log = (tmp_path / "logs" / "blog.log").read_text(encoding="utf-8")
    error_log = (tmp_path / "logs" / "blog.error.log").read_text(encoding="utf-8")

    assert "info message" not in blog_log
    assert "error message" in error_log

    for handler in logger.handlers:
        handler.close()


def test_it_build_logger_fails_on_invalid_log_level(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LOG_LEVEL", "loud")

    with pytest.raises(ValueError, match="LOG_LEVEL"):
        bootstrap.build_logger()


def test_it_build_logger_closes_old_file_handlers(
    monkeypatch: pytest.MonkeyPatch, tmp_path
) -> None:
    use_tmp_logs(monkeypatch, tmp_path)

    logger = bootstrap.build_logger()
    first_handlers = list(logger.handlers)

    bootstrap.build_logger()

    assert all(handler.stream is None for handler in first_handlers)

    for handler in logger.handlers:
        handler.close()
