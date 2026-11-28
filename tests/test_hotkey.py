import pytest
from pynput import keyboard

from hotkey import resolve_hotkey


@pytest.mark.parametrize("hotkey_name, expected_key", [("Pause", keyboard.Key.pause),
                                                        ("pause", keyboard.Key.pause),
                                                        ("PAUSE", keyboard.Key.pause),
                                                        ("F9", keyboard.Key.f9),
                                                        ("f9", keyboard.Key.f9),
                                                        ("  F9  ", keyboard.Key.f9)])
def test_resolves_known_key_names(hotkey_name, expected_key):
	assert resolve_hotkey(hotkey_name) == expected_key


@pytest.mark.parametrize("hotkey_name", ["banana", "", "   ", "F99"])
def test_unrecognized_name_raises(hotkey_name):
	with pytest.raises(ValueError, match="Unrecognized hotkey"):
		resolve_hotkey(hotkey_name)


def test_error_message_lists_valid_names():
	with pytest.raises(ValueError, match="Valid names: .*pause"):
		resolve_hotkey("banana")
