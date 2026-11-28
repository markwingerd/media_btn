import os
import tomllib
from pathlib import Path

DEFAULT_HOTKEY_NAME = "Pause"


def _config_file_path() -> Path:
	appdata_directory = os.environ.get("APPDATA")
	if not appdata_directory:
		raise RuntimeError("%APPDATA% is not set, cannot locate the config file")
	return Path(appdata_directory) / "media_btn" / "config.toml"


def load_hotkey_name() -> str:
	"""Return the configured hotkey name, creating the config file with defaults on first run."""
	config_path = _config_file_path()
	if not config_path.exists():
		config_path.parent.mkdir(parents=True, exist_ok=True)
		config_path.write_text(f'hotkey = "{DEFAULT_HOTKEY_NAME}"\n', encoding="utf-8")

	try:
		with config_path.open("rb") as config_file:
			config = tomllib.load(config_file)
	except tomllib.TOMLDecodeError as decode_error:
		raise RuntimeError(f"Invalid TOML in {config_path}: {decode_error}") from decode_error

	hotkey_name = config.get("hotkey")
	if not isinstance(hotkey_name, str) or not hotkey_name:
		raise RuntimeError(f"{config_path} must contain a non-empty string 'hotkey', e.g. hotkey = \"{DEFAULT_HOTKEY_NAME}\"")
	return hotkey_name
