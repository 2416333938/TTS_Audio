# TTS大模型语音合成 - 用于教师生成录音的软件
# Copyright (C) 2026 李天月
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
import base64
import hashlib
import io
import math
import os
import re
import sys
import threading
import time
import wave
from concurrent.futures import ThreadPoolExecutor
from functools import partial

from dotenv import load_dotenv
from openai import OpenAI
from PyQt5.QtCore import pyqtSignal, QThread
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox

import Ui_synthesized_recording


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(BASE_DIR, "Audio")
os.makedirs(AUDIO_DIR, exist_ok=True)


def read_api_key() -> str:
    load_dotenv(os.path.join(BASE_DIR, ".env"))
    api_key = os.getenv("MIMO_API_KEY")
    if not api_key:
        raise ValueError("未在 .env 文件中找到 MIMO_API_KEY")
    return api_key


client = None


def get_client():
    global client
    if client is None:
        client = OpenAI(
            api_key=read_api_key(),
            base_url="https://api.xiaomimimo.com/v1",
        )
    return client


class 音频合成限流器:
    def __init__(self, 每秒最大合成数):
        rate = float(每秒最大合成数)
        if not math.isfinite(rate) or rate <= 0:
            raise ValueError("每秒合成数量必须是大于 0 的有限数字")

        self.rate = rate
        self.capacity = max(1.0, rate)
        self.tokens = self.capacity
        self.updated_at = time.monotonic()
        self.lock = threading.Lock()

    def acquire(self):
        while True:
            with self.lock:
                now = time.monotonic()
                elapsed = now - self.updated_at
                self.tokens = min(
                    self.capacity,
                    self.tokens + elapsed * self.rate,
                )
                self.updated_at = now

                if self.tokens >= 1:
                    self.tokens -= 1
                    return

                wait_seconds = (1 - self.tokens) / self.rate

            time.sleep(max(wait_seconds, 0.01))


合成限流器 = 音频合成限流器(30)
MAX_WORKERS = 30
_窗口 = None


def 合成音频(text, progress_callback=None):
    cache_key = hashlib.sha256(text.encode("utf-8")).hexdigest()
    cache_path = os.path.join(AUDIO_DIR, f"{cache_key}.wav")

    if os.path.isfile(cache_path):
        try:
            with open(cache_path, "rb") as audio_file:
                cached_audio = audio_file.read()
            with wave.open(io.BytesIO(cached_audio), "rb") as wav:
                wav.readframes(wav.getnframes())
        except (wave.Error, EOFError, OSError):
            message = f"缓存音频无效，重新合成：{text}"
            print(message)
            if progress_callback:
                progress_callback(message)
            try:
                os.remove(cache_path)
            except OSError as error:
                message = f"删除无效缓存失败：{error}"
                print(message)
                if progress_callback:
                    progress_callback(message)
        else:
            message = f"使用缓存：{text}"
            print(message)
            if progress_callback:
                progress_callback(message)
            return cached_audio

    合成限流器.acquire()
    message = f"正在合成：{text} ..."
    print(message)
    if progress_callback:
        progress_callback(message)

    resp = get_client().chat.completions.create(
        model="mimo-v2.5-tts",
        modalities=["text", "audio"],
        audio={"voice": "mimo_default", "format": "wav"},
        messages=[
            {"role": "user", "content": "<style>开心</style>"},
            {"role": "assistant", "content": text},
        ],
    )

    audio_data = base64.b64decode(
        resp.choices[0].message.audio.data,
        validate=True,
    )
    with wave.open(io.BytesIO(audio_data), "rb") as wav:
        wav.readframes(wav.getnframes())
    with open(cache_path, "wb") as cache_file:
        cache_file.write(audio_data)
    return audio_data


def 合成并保存音频(
    text,
    filename="test_output.wav",
    间隔秒数=0,
    progress_callback=None,
):
    segments = [
        segment.strip()
        for segment in re.split(r" {2}", text)
        if segment.strip()
    ]
    if not segments:
        raise ValueError("请输入要合成的文本")

    interval_seconds = float(间隔秒数)
    if not math.isfinite(interval_seconds) or interval_seconds < 0:
        raise ValueError("间隔时间必须是大于或等于 0 的有限数字")

    pcm_segments = []
    wav_format = None

    unique_segments = list(dict.fromkeys(segments))
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        synthesize = partial(合成音频, progress_callback=progress_callback)
        audio_by_segment = dict(
            zip(unique_segments, executor.map(synthesize, unique_segments))
        )

    for segment in segments:
        with wave.open(io.BytesIO(audio_by_segment[segment]), "rb") as wav:
            format_info = (
                wav.getnchannels(),
                wav.getsampwidth(),
                wav.getframerate(),
            )
            if wav_format is None:
                wav_format = format_info
            elif format_info != wav_format:
                raise ValueError("分段音频的 WAV 格式不一致，无法合并")
            pcm_segments.append(wav.readframes(wav.getnframes()))

    channels, sampwidth, framerate = wav_format
    silence_frames = round(interval_seconds * framerate)
    silence = bytes(silence_frames * channels * sampwidth)
    output_pcm = silence.join(pcm_segments)

    with wave.open(str(filename), "wb") as output:
        output.setnchannels(channels)
        output.setsampwidth(sampwidth)
        output.setframerate(framerate)
        output.writeframes(output_pcm)

    message = f"已生成 {filename}"
    print(message)
    if progress_callback:
        progress_callback(message)


class 合成工作线程(QThread):
    progress = pyqtSignal(str)
    succeeded = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(self, text, interval_seconds, rate):
        super().__init__()
        self.text = text
        self.interval_seconds = interval_seconds
        self.rate = rate

    def run(self):
        global 合成限流器

        try:
            合成限流器 = 音频合成限流器(self.rate)
            output_path = os.path.join(BASE_DIR, "test_output.wav")
            合成并保存音频(
                self.text,
                filename=output_path,
                间隔秒数=self.interval_seconds,
                progress_callback=self.progress.emit,
            )
        except Exception as error:
            self.failed.emit(str(error))
        else:
            self.succeeded.emit(output_path)


class 合成音频窗口(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_synthesized_recording.Ui_widget()
        self.ui.setupUi(self)
        self.setCentralWidget(self.ui.widget)
        self.setWindowTitle("合成音频")
        self.resize(603, 533)

        self.ui.rate.setValue(30)
        self.ui.time.setValue(2)
        self.ui.textEdit.setPlaceholderText(
            "请输入要合成的文本，用两个空格分隔分段"
        )
        self.ui.ok.clicked.connect(self._start)
        self.ui.close.clicked.connect(self.close)
        self.worker = None

    def _start(self):
        if self.worker is not None and self.worker.isRunning():
            return

        text = self.ui.textEdit.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "输入错误", "请输入要合成的文本")
            return

        self.ui.ok.setEnabled(False)
        self.ui.log.clear()
        self.ui.log.append("正在准备合成...")
        self.worker = 合成工作线程(
            text,
            interval_seconds=self.ui.time.value(),
            rate=self.ui.rate.value(),
        )
        self.worker.progress.connect(self.ui.log.append)
        self.worker.succeeded.connect(self._on_success)
        self.worker.failed.connect(self._on_failure)
        self.worker.finished.connect(self._on_thread_finished)
        self.worker.start()

    def _on_success(self, output_path):
        self.ui.log.append(f"合成完成：{output_path}")

    def _on_failure(self, message):
        self.ui.log.append(f"合成失败：{message}")
        QMessageBox.critical(self, "合成失败", message)

    def _on_thread_finished(self):
        self.ui.ok.setEnabled(True)


def main(parent=None):
    global _窗口

    app = QApplication.instance() or QApplication(sys.argv)
    _窗口 = 合成音频窗口()
    _窗口.show()

    if parent is not None:
        def pump_qt_events():
            if _窗口 is not None and _窗口.isVisible():
                app.processEvents()
                parent.after(10, pump_qt_events)

        parent.after(10, pump_qt_events)
        return _窗口

    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
