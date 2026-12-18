import threading
import queue
import time
import subprocess
import winsound

try:
    import importlib
    pyttsx3 = importlib.import_module("pyttsx3")
    HAS_TTS = True
except ImportError:
    HAS_TTS = False


class CyberAudioEngine:
    """
    Tactical Audio & Single-Channel AI Voice Engine.
    Uses a serialized speech queue + lock so voices NEVER overlap
    or speak twice at the same time.
    """
    _speech_queue = queue.Queue()
    _worker_started = False
    _lock = threading.Lock()

    @classmethod
    def _ensure_worker(cls):
        with cls._lock:
            if not cls._worker_started:
                cls._worker_started = True
                threading.Thread(target=cls._speech_worker, daemon=True).start()

    @classmethod
    def _speech_worker(cls):
        while True:
            text = cls._speech_queue.get()
            if not text:
                cls._speech_queue.task_done()
                continue

            spoke_ok = False
            if HAS_TTS:
                try:
                    engine = pyttsx3.init()
                    engine.setProperty("rate", 168)
                    engine.setProperty("volume", 1.0)
                    voices = engine.getProperty("voices")
                    for v in voices:
                        if "david" in v.name.lower() or "zira" in v.name.lower():
                            engine.setProperty("voice", v.id)
                            break
                    engine.say(text)
                    engine.runAndWait()
                    engine.stop()
                    spoke_ok = True
                except Exception:
                    spoke_ok = False

            # Clean Windows SAPI fallback if pyttsx3 is unavailable in active venv
            if not spoke_ok:
                try:
                    safe_txt = text.replace("'", "").replace('"', "")
                    cmd = (
                        "Add-Type -AssemblyName System.Speech; "
                        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                        "$s.Rate = 1; "
                        f"$s.Speak('{safe_txt}')"
                    )
                    subprocess.run(
                        ["powershell", "-NoProfile", "-Command", cmd],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        creationflags=0x08000000
                    )
                except Exception:
                    pass

            cls._speech_queue.task_done()

    @classmethod
    def speak_tactical(cls, text, interrupt=True):
        """Queues a single clean tactical voice briefing without overlap."""
        cls._ensure_worker()
        if interrupt:
            while not cls._speech_queue.empty():
                try:
                    cls._speech_queue.get_nowait()
                    cls._speech_queue.task_done()
                except Exception:
                    break
        cls._speech_queue.put(text)

    @staticmethod
    def play_target_blip():
        def _beep():
            try:
                winsound.Beep(950, 75)
            except Exception:
                pass
        threading.Thread(target=_beep, daemon=True).start()

    @staticmethod
    def play_target_locked():
        def _lock():
            try:
                winsound.Beep(1100, 90)
                time.sleep(0.04)
                winsound.Beep(1450, 140)
            except Exception:
                pass
        threading.Thread(target=_lock, daemon=True).start()

    @staticmethod
    def play_critical_alarm():
        def _alarm():
            try:
                end_t = time.time() + 4.0
                while time.time() < end_t:
                    winsound.Beep(1600, 180)
                    time.sleep(0.08)
                    winsound.Beep(1150, 180)
                    time.sleep(0.08)
            except Exception:
                pass
        threading.Thread(target=_alarm, daemon=True).start()
    @staticmethod
    def play_radar_sweep_ping():
        def _ping():
            try:
                winsound.Beep(650, 35)
            except Exception:
                pass
        threading.Thread(target=_ping, daemon=True).start()

    @classmethod
    def play_critical_alarm_4s(cls):
        cls.play_critical_alarm()    