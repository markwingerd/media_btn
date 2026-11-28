import logging
import signal
import sys
import threading

from config import load_hotkey_name
from hotkey import resolve_hotkey, start_hotkey_listener
from media import toggle_play_pause

logger = logging.getLogger("media_btn")


def toggle_and_log() -> None:
	try:
		was_toggled = toggle_play_pause()
	except Exception:
		logger.exception("Failed to toggle play/pause")
		return
	if not was_toggled:
		logger.warning("No active media session accepted the toggle")


def main() -> int:
	logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

	try:
		hotkey_name = load_hotkey_name()
		hotkey = resolve_hotkey(hotkey_name)
	except (RuntimeError, ValueError) as startup_error:
		logger.error("%s", startup_error)
		return 1

	shutdown_requested = threading.Event()
	for shutdown_signal in (signal.SIGINT, signal.SIGTERM, signal.SIGBREAK):
		signal.signal(shutdown_signal, lambda signal_number, frame: shutdown_requested.set())

	listener = start_hotkey_listener(hotkey, toggle_and_log)
	logger.info("Listening for '%s' (Ctrl+C to quit)", hotkey_name)

	while not shutdown_requested.wait(timeout=0.5):
		pass

	listener.stop()
	listener.join()
	logger.info("Shut down cleanly")
	return 0


if __name__ == "__main__":
	sys.exit(main())
