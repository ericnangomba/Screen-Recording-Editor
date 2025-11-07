import reflex as rx
from app.state import AppState


def recording_controls() -> rx.Component:
    """Controls for starting, stopping, and pausing recording."""
    return rx.el.div(
        rx.el.div(
            rx.match(
                AppState.recording_status,
                (
                    "Idle",
                    rx.el.button(
                        rx.icon(tag="circle", class_name="h-4 w-4 mr-2"),
                        "Start Recording",
                        on_click=AppState.start_recording,
                        class_name="flex items-center justify-center px-4 py-2 bg-red-600 text-white rounded-lg font-medium hover:bg-red-700 transition-colors duration-200 shadow-sm",
                    ),
                ),
                (
                    "Recording",
                    rx.el.button(
                        rx.icon(tag="pause", class_name="h-4 w-4 mr-2"),
                        "Pause",
                        on_click=AppState.pause_recording,
                        class_name="flex items-center justify-center px-4 py-2 bg-yellow-500 text-white rounded-lg font-medium hover:bg-yellow-600 transition-colors duration-200",
                    ),
                ),
                (
                    "Paused",
                    rx.el.button(
                        rx.icon(tag="play", class_name="h-4 w-4 mr-2"),
                        "Resume",
                        on_click=AppState.resume_recording,
                        class_name="flex items-center justify-center px-4 py-2 bg-green-500 text-white rounded-lg font-medium hover:bg-green-600 transition-colors duration-200",
                    ),
                ),
            ),
            rx.el.button(
                rx.icon(tag="square", class_name="h-4 w-4 mr-2"),
                "Stop",
                on_click=AppState.stop_recording,
                disabled=AppState.recording_status == "Idle",
                class_name="flex items-center justify-center px-4 py-2 bg-gray-200 text-gray-700 rounded-lg font-medium hover:bg-gray-300 transition-colors duration-200 disabled:opacity-50 disabled:cursor-not-allowed",
            ),
            class_name="flex items-center gap-4",
        ),
        rx.el.div(
            rx.el.p("Status:", class_name="text-sm font-medium text-gray-600"),
            rx.el.p(
                AppState.recording_status,
                class_name="text-sm font-semibold text-gray-800 ml-2 px-2 py-1 bg-gray-100 rounded-md",
            ),
            rx.el.p(
                AppState.formatted_duration,
                class_name="text-sm font-mono text-gray-600 ml-auto",
            ),
            class_name="flex items-center",
        ),
        class_name="flex items-center justify-between p-4 bg-white border-b border-gray-200 rounded-t-xl",
    )


def settings_panel() -> rx.Component:
    """Panel for configuring recording settings."""
    video_quality_options = ["720p HD", "1080p Full HD", "4K Ultra HD"]
    frame_rate_options = ["30 FPS", "60 FPS"]
    audio_setting_options = ["48kHz Stereo", "44.1kHz Stereo", "Mono"]
    return rx.el.div(
        rx.el.h3("Recording Settings", class_name="font-semibold text-gray-800 mb-4"),
        rx.el.div(
            rx.el.label(
                "Video Quality", class_name="text-sm font-medium text-gray-700 mb-1"
            ),
            rx.el.select(
                rx.foreach(
                    video_quality_options, lambda opt: rx.el.option(opt, value=opt)
                ),
                value=AppState.video_quality,
                on_change=AppState.set_video_quality,
                class_name="w-full p-2 border border-gray-300 rounded-lg bg-white text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500",
            ),
            class_name="mb-4",
        ),
        rx.el.div(
            rx.el.label(
                "Frame Rate", class_name="text-sm font-medium text-gray-700 mb-1"
            ),
            rx.el.select(
                rx.foreach(
                    frame_rate_options, lambda opt: rx.el.option(opt, value=opt)
                ),
                value=AppState.frame_rate,
                on_change=AppState.set_frame_rate,
                class_name="w-full p-2 border border-gray-300 rounded-lg bg-white text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500",
            ),
            class_name="mb-4",
        ),
        rx.el.div(
            rx.el.label(
                "Audio Settings", class_name="text-sm font-medium text-gray-700 mb-1"
            ),
            rx.el.select(
                rx.foreach(
                    audio_setting_options, lambda opt: rx.el.option(opt, value=opt)
                ),
                value=AppState.audio_setting,
                on_change=AppState.set_audio_setting,
                class_name="w-full p-2 border border-gray-300 rounded-lg bg-white text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500",
            ),
        ),
        class_name="w-80 p-6 bg-white border-l border-gray-200 h-full shrink-0",
    )


def recording_view() -> rx.Component:
    """The main view for the recording screen."""
    return rx.el.div(
        rx.el.div(
            recording_controls(),
            rx.el.div(
                rx.el.div(
                    rx.cond(
                        AppState.recording_status == "Idle",
                        rx.el.div(
                            rx.icon(
                                tag="monitor", class_name="h-16 w-16 text-gray-400"
                            ),
                            rx.el.p(
                                "Screen Preview",
                                class_name="mt-4 text-lg font-medium text-gray-600",
                            ),
                            rx.el.p(
                                "Start recording to see a live preview.",
                                class_name="mt-1 text-sm text-gray-500",
                            ),
                            class_name="flex flex-col items-center justify-center h-full text-center",
                        ),
                        rx.image(
                            src=rx.get_upload_url(AppState.preview_image_url),
                            class_name="w-full h-full object-contain",
                        ),
                    ),
                    class_name="flex-grow bg-gray-900 rounded-b-xl border border-gray-200 border-t-0 flex items-center justify-center",
                ),
                settings_panel(),
                class_name="flex flex-grow overflow-hidden",
            ),
            class_name="flex flex-col w-full h-full bg-white shadow-sm rounded-xl border border-gray-200",
        ),
        class_name="w-full h-full p-6",
    )