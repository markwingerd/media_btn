import asyncio
import sys
import threading

from winrt.windows.media.control import GlobalSystemMediaTransportControlsSessionManager


def _require_windows() -> None:
	if sys.platform != "win32":
		raise RuntimeError(f"media_btn only supports Windows, detected '{sys.platform}'")


def _run_event_loop_forever(event_loop:asyncio.AbstractEventLoop) -> None:
	asyncio.set_event_loop(event_loop)
	event_loop.run_forever()


_require_windows()

_winrt_event_loop = asyncio.new_event_loop()
threading.Thread(
		target=_run_event_loop_forever,
		args=(_winrt_event_loop,),
		name="winrt-event-loop",
		daemon=True).start()


async def _toggle_current_session() -> bool:
	session_manager = await GlobalSystemMediaTransportControlsSessionManager.request_async()
	current_session = session_manager.get_current_session()
	if current_session is None:
		return False
	return await current_session.try_toggle_play_pause_async()


def toggle_play_pause() -> bool:
	"""Toggle the most recently active media session.

	Returns True if a session accepted the toggle, False if there was no
	active session or the session rejected it.
	"""
	pending_toggle = asyncio.run_coroutine_threadsafe(_toggle_current_session(), _winrt_event_loop)
	return pending_toggle.result(timeout=5)
