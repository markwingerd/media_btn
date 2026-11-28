import logging
import logging.handlers
import signal
import sys
import threading

from config import load_hotkey_name, log_file_path
from hotkey import resolve_hotkey, start_hotkey_listener
from media import toggle_play_pause

logger = logging.getLogger("media_btn")

LOG_FORMAT = "%(asctime)s %(levelname)s %(message)s"
MAX_LOG_FILE_BYTES = 512 * 1024


def configure_logging() -> None:
	"""Log to a rotating file, plus the console when one exists (pythonw.exe has none)."""
	handlers: list[logging.Handler] = []
	if sys.stderr is not None:
		handlers.append(logging.StreamHandler())

	log_file_error = None
	try:
		handlers.append(logging.handlers.RotatingFileHandler(filename=log_file_path(),
		                                                     maxBytes=MAX_LOG_FILE_BYTES,
		                                                     backupCount=1,
		                                                     encoding="utf-8"))
	except (RuntimeError, OSError) as error:
		log_file_error = error

	logging.basicConfig(level=logging.INFO, format=LOG_FORMAT, handlers=handlers)
	if log_file_error is not None:
		logger.error("Could not open log file, continuing without it: %s", log_file_error)


def toggle_and_log() -> None:
	try:
		was_toggled = toggle_play_pause()
	except Exception:
		logger.exception("Failed to toggle play/pause")
		return
	if not was_toggled:
		logger.warning("No active media session accepted the toggle")


def main() -> int:
	configure_logging()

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
