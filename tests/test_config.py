import pytest

from config import DEFAULT_HOTKEY_NAME, load_hotkey_name


@pytest.fixture
def appdata_directory(tmp_path, monkeypatch):
	monkeypatch.setenv("APPDATA", str(tmp_path))
	return tmp_path


def _config_path(appdata_directory):
	return appdata_directory / "media_btn" / "config.toml"


def test_first_run_creates_default_config(appdata_directory):
	assert load_hotkey_name() == DEFAULT_HOTKEY_NAME
	assert _config_path(appdata_directory).read_text(encoding="utf-8") == f'hotkey = "{DEFAULT_HOTKEY_NAME}"\n'


def test_reads_custom_hotkey(appdata_directory):
	config_path = _config_path(appdata_directory)
	config_path.parent.mkdir(parents=True)
	config_path.write_text('hotkey = "F9"\n', encoding="utf-8")

	assert load_hotkey_name() == "F9"


def test_existing_config_is_not_overwritten(appdata_directory):
	config_path = _config_path(appdata_directory)
	config_path.parent.mkdir(parents=True)
	config_path.write_text('hotkey = "F9"\n', encoding="utf-8")

	load_hotkey_name()

	assert config_path.read_text(encoding="utf-8") == 'hotkey = "F9"\n'


def test_missing_appdata_raises(monkeypatch):
	monkeypatch.delenv("APPDATA", raising=False)

	with pytest.raises(RuntimeError, match="APPDATA"):
		load_hotkey_name()


def test_invalid_toml_raises(appdata_directory):
	config_path = _config_path(appdata_directory)
	config_path.parent.mkdir(parents=True)
	config_path.write_text("hotkey = = broken", encoding="utf-8")

	with pytest.raises(RuntimeError, match="Invalid TOML"):
		load_hotkey_name()


@pytest.mark.parametrize("config_text", ['other = "value"\n', 'hotkey = 9\n', 'hotkey = ""\n'])
def test_missing_or_bad_hotkey_value_raises(appdata_directory, config_text):
	config_path = _config_path(appdata_directory)
	config_path.parent.mkdir(parents=True)
	config_path.write_text(config_text, encoding="utf-8")

	with pytest.raises(RuntimeError, match="non-empty string 'hotkey'"):
		load_hotkey_name()
