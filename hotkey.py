from collections.abc import Callable

from pynput import keyboard


def resolve_hotkey(hotkey_name:str) -> keyboard.Key:
	"""Map a config key name such as "Pause" or "F9" to a pynput Key, case-insensitively."""
	key_by_lowercase_name = {key.name: key for key in keyboard.Key}
	resolved_key = key_by_lowercase_name.get(hotkey_name.strip().lower())
	if resolved_key is None:
		valid_names = ", ".join(sorted(key_by_lowercase_name))
		raise ValueError(f"Unrecognized hotkey '{hotkey_name}'. Valid names: {valid_names}")
	return resolved_key


def start_hotkey_listener(hotkey:keyboard.Key, on_hotkey_released:Callable[[], None]) -> keyboard.Listener:
	"""Start a non-blocking global listener that fires the callback once per hotkey release.

	Triggering on key-up means holding the key down (auto-repeat) fires only once.
	The callback runs on the listener thread, so it should return quickly.
	"""
	def on_release(released_key) -> None:
		if released_key == hotkey:
			on_hotkey_released()

	listener = keyboard.Listener(on_release=on_release)
	listener.start()
	return listener
