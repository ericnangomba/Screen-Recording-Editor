import reflex as rx
import asyncio
from typing import Literal
from PIL import Image, ImageDraw, ImageFont
import time
import logging
import mss
import numpy as np

Page = Literal["Recording", "Editor", "Export"]
RecordingStatus = Literal["Idle", "Recording", "Paused"]
VideoQuality = Literal["720p HD", "1080p Full HD", "4K Ultra HD"]
FrameRate = Literal["30 FPS", "60 FPS"]
AudioSetting = Literal["48kHz Stereo", "44.1kHz Stereo", "Mono"]


class AppState(rx.State):
    """Manages the global state of the ScreenFlow application."""

    current_page: Page = "Recording"
    nav_items: list[dict[str, str]] = [
        {"name": "Recording", "icon": "video"},
        {"name": "Editor", "icon": "scissors"},
        {"name": "Export", "icon": "upload"},
    ]
    recording_status: RecordingStatus = "Idle"
    recording_duration: int = 0
    is_timer_running: bool = False
    video_quality: VideoQuality = "1080p Full HD"
    frame_rate: FrameRate = "60 FPS"
    audio_setting: AudioSetting = "48kHz Stereo"
    preview_image_url: str = "/placeholder.svg"
    recorded_frames: list[str] = []
    is_playing: bool = False
    current_frame_index: int = 0
    timeline_zoom: float = 1.0
    playback_volume: int = 100
    previous_playback_volume: int = 100
    export_progress: int = 0
    fade_in_duration: float = 0.0
    fade_out_duration: float = 0.0
    waveform_data: list[int] = []

    @rx.var
    def volume_level(self) -> int:
        """The current volume level as a percentage for the meter."""
        return self.playback_volume

    @rx.var
    def formatted_duration(self) -> str:
        """Formats the recording duration into HH:MM:SS."""
        hours, remainder = divmod(self.recording_duration, 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02}:{minutes:02}:{seconds:02}"

    @rx.var
    def total_frames(self) -> int:
        """The total number of recorded frames."""
        return len(self.recorded_frames)

    @rx.var
    def current_preview_frame(self) -> str:
        """The filename of the current frame to be displayed in the editor."""
        if 0 <= self.current_frame_index < self.total_frames:
            return self.recorded_frames[self.current_frame_index]
        if self.total_frames > 0:
            return self.recorded_frames[0]
        return ""

    @rx.var
    def _frame_rate_value(self) -> int:
        """Parses the integer value from the frame_rate string."""
        try:
            return int(self.frame_rate.split()[0])
        except (ValueError, IndexError) as e:
            logging.exception(f"Error parsing frame rate: {e}")
            return 30

    @rx.var
    def total_duration(self) -> float:
        """Calculates the total duration of the recording in seconds."""
        return self.total_frames / self._frame_rate_value

    @rx.var
    def current_time(self) -> float:
        """Calculates the current playback time in seconds."""
        return self.current_frame_index / self._frame_rate_value

    @rx.var
    def formatted_current_time(self) -> str:
        """Formats the current time into HH:MM:SS."""
        hours, remainder = divmod(int(self.current_time), 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02}:{minutes:02}:{seconds:02}"

    @rx.var
    def formatted_total_duration(self) -> str:
        """Formats the total duration into HH:MM:SS."""
        hours, remainder = divmod(int(self.total_duration), 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02}:{minutes:02}:{seconds:02}"

    playback_speed: str = "1x"

    @rx.var
    def playback_rate(self) -> float:
        """Parses the float value from the playback_speed string."""
        try:
            return float(self.playback_speed.replace("x", ""))
        except ValueError as e:
            logging.exception(f"Error parsing playback speed: {e}")
            return 1.0

    @rx.event
    def set_page(self, page_name: Page):
        """Sets the current page to display."""
        self.current_page = page_name

    @rx.event
    def start_recording(self):
        """Starts the recording timer."""
        self.recording_status = "Recording"
        self.is_timer_running = True
        return AppState.tick

    @rx.event
    def pause_recording(self):
        """Pauses the recording timer."""
        self.recording_status = "Paused"
        self.is_timer_running = False

    @rx.event
    def resume_recording(self):
        """Resumes the recording timer."""
        self.recording_status = "Recording"
        self.is_timer_running = True
        return AppState.tick

    @rx.event
    def stop_recording(self):
        """Stops the recording timer and resets duration."""
        self.recording_status = "Idle"
        self.is_timer_running = False
        self.recording_duration = 0
        self.preview_image_url = "/placeholder.svg"

    @rx.event(background=True)
    async def tick(self):
        """Increments the recording duration and captures a new frame."""
        with mss.mss() as sct:
            monitor = sct.monitors[1]
            sct.grab(monitor)
            last_tick_time = time.time()
            frame_count = 0
            while True:
                async with self:
                    if not self.is_timer_running:
                        break
                    current_time = time.time()
                    if current_time - last_tick_time >= 1.0:
                        self.recording_duration += 1
                        last_tick_time = current_time
                    sct_img = sct.grab(monitor)
                    img = Image.frombytes(
                        "RGB", sct_img.size, sct_img.bgra, "raw", "BGRX"
                    )
                    filename = self._save_frame(img, frame_count)
                    self.preview_image_url = filename
                    self.recorded_frames.append(filename)
                    frame_count += 1
                await asyncio.sleep(1 / self._frame_rate_value)

    def _save_frame(self, img: Image.Image, frame_number: int) -> str:
        """Saves a captured frame to a file and returns the filename."""
        upload_dir = rx.get_upload_dir()
        upload_dir.mkdir(parents=True, exist_ok=True)
        filename = f"frame_{frame_number:06d}.png"
        file_path = upload_dir / filename
        img.save(file_path, "PNG")
        return filename

    @rx.event
    def toggle_play_pause(self):
        """Toggles video playback in the editor."""
        self.is_playing = not self.is_playing
        if self.is_playing:
            if self.current_frame_index >= self.total_frames - 1:
                self.current_frame_index = 0
            return AppState.play_tick

    @rx.event(background=True)
    async def play_tick(self):
        """Advances the video frame by frame during playback."""
        while True:
            async with self:
                if (
                    not self.is_playing
                    or self.current_frame_index >= self.total_frames - 1
                ):
                    self.is_playing = False
                    break
                self.current_frame_index += 1
            await asyncio.sleep(1 / (self._frame_rate_value * self.playback_rate))

    @rx.event
    def seek_timeline(self, frame_index: int):
        """Seeks to a specific frame in the timeline."""
        self.current_frame_index = frame_index
        self.is_playing = False

    @rx.event
    def next_frame(self):
        """Moves to the next frame."""
        if self.current_frame_index < self.total_frames - 1:
            self.current_frame_index += 1

    @rx.event
    def previous_frame(self):
        """Moves to the previous frame."""
        if self.current_frame_index > 0:
            self.current_frame_index -= 1

    @rx.event
    def reset_playback(self):
        """Resets playback to the beginning."""
        self.current_frame_index = 0
        self.is_playing = False

    @rx.event
    def set_playback_speed(self, speed: str):
        """Sets the playback speed."""
        self.playback_speed = speed

    @rx.event
    def set_playback_volume(self, volume: int):
        """Sets the playback volume."""
        self.playback_volume = volume

    @rx.event
    def toggle_mute(self):
        """Toggles playback volume between 0 and the previous value."""
        if self.playback_volume > 0:
            self.previous_playback_volume = self.playback_volume
            self.playback_volume = 0
        else:
            self.playback_volume = self.previous_playback_volume

    @rx.event
    def set_fade_in(self, duration: float):
        """Sets the fade in duration."""
        self.fade_in_duration = duration

    @rx.event
    def set_fade_out(self, duration: float):
        """Sets the fade out duration."""
        self.fade_out_duration = duration

    @rx.event
    def generate_waveform(self):
        """Generates dummy waveform data."""
        if self.total_frames > 0:
            self.waveform_data = [
                int(abs(np.sin(i / 10)) * 100) for i in range(self.total_frames)
            ]
        else:
            self.waveform_data = []

    @rx.event(background=True)
    async def start_export(self):
        """Starts the video export process."""
        total_frames_to_export = self.total_frames
        if total_frames_to_export == 0:
            return
        for i in range(total_frames_to_export):
            async with self:
                self.export_progress = int((i + 1) / total_frames_to_export * 100)
            await asyncio.sleep(0.05)
        await asyncio.sleep(2)
        async with self:
            self.export_progress = 0