import reflex as rx
from app.state import AppState
from app.components.timeline import timeline_view


def video_preview() -> rx.Component:
    """The video preview player."""
    return rx.el.div(
        rx.image(
            src=rx.cond(
                AppState.current_preview_frame,
                rx.get_upload_url(AppState.current_preview_frame),
                "/placeholder.svg",
            ),
            class_name="w-full h-full object-contain",
        ),
        class_name="flex-grow bg-gray-900 rounded-lg border border-gray-200 flex items-center justify-center aspect-video",
    )


def playback_controls() -> rx.Component:
    """Controls for video playback."""
    playback_speed_options = ["0.25x", "0.5x", "1x", "1.5x", "2x"]
    return rx.el.div(
        rx.el.div(
            rx.el.p(
                AppState.formatted_current_time,
                class_name="text-sm font-mono text-gray-600",
            ),
            class_name="w-24 text-center",
        ),
        rx.el.div(
            rx.el.button(
                rx.icon(tag="rewind", class_name="h-5 w-5"),
                on_click=AppState.reset_playback,
                class_name="p-2 rounded-full hover:bg-gray-100 transition-colors",
                disabled=AppState.total_frames == 0,
            ),
            rx.el.button(
                rx.icon(tag="skip-back", class_name="h-5 w-5"),
                on_click=AppState.previous_frame,
                class_name="p-2 rounded-full hover:bg-gray-100 transition-colors",
                disabled=AppState.total_frames == 0,
            ),
            rx.el.button(
                rx.cond(
                    AppState.is_playing,
                    rx.icon(tag="pause", class_name="h-6 w-6 text-white"),
                    rx.icon(tag="play", class_name="h-6 w-6 text-white"),
                ),
                on_click=AppState.toggle_play_pause,
                class_name="p-3 rounded-full bg-blue-600 hover:bg-blue-700 transition-colors shadow-lg",
                disabled=AppState.total_frames == 0,
            ),
            rx.el.button(
                rx.icon(tag="skip-forward", class_name="h-5 w-5"),
                on_click=AppState.next_frame,
                class_name="p-2 rounded-full hover:bg-gray-100 transition-colors",
                disabled=AppState.total_frames == 0,
            ),
            class_name="flex items-center justify-center gap-2",
        ),
        rx.el.div(
            rx.el.button(
                rx.icon(
                    rx.cond(
                        AppState.playback_volume == 0,
                        "volume-x",
                        rx.cond(AppState.playback_volume < 50, "volume-1", "volume-2"),
                    ),
                    class_name="h-5 w-5 text-gray-600",
                ),
                on_click=AppState.toggle_mute,
                class_name="p-1 rounded-full hover:bg-gray-100",
            ),
            rx.el.input(
                type="range",
                min=0,
                max=100,
                default_value=AppState.playback_volume.to_string(),
                on_change=AppState.set_playback_volume.throttle(50),
                key=AppState.playback_volume,
                class_name="w-24 h-1 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-blue-600",
            ),
            rx.el.select(
                rx.foreach(
                    playback_speed_options, lambda opt: rx.el.option(opt, value=opt)
                ),
                value=AppState.playback_speed,
                on_change=AppState.set_playback_speed,
                class_name="text-sm border-none bg-transparent focus:ring-0",
            ),
            rx.el.p(
                AppState.formatted_total_duration,
                class_name="text-sm font-mono text-gray-600",
            ),
            class_name="flex items-center gap-4 w-64 justify-end",
        ),
        class_name="flex items-center justify-between w-full max-w-4xl mx-auto p-2",
    )


def editor_view() -> rx.Component:
    """The main view for the video editor."""
    return rx.el.div(
        rx.cond(
            AppState.total_frames > 0,
            rx.el.div(
                video_preview(),
                rx.el.div(
                    playback_controls(),
                    timeline_view(),
                    class_name="flex flex-col items-center w-full bg-white border-t border-gray-200 p-4 rounded-b-xl",
                ),
                class_name="flex flex-col h-full w-full max-w-6xl mx-auto",
            ),
            rx.el.div(
                rx.icon(tag="film", class_name="h-16 w-16 text-gray-400"),
                rx.el.p(
                    "Video Editor", class_name="mt-4 text-lg font-medium text-gray-600"
                ),
                rx.el.p(
                    "Record a video to start editing.",
                    class_name="mt-1 text-sm text-gray-500",
                ),
                class_name="flex flex-col items-center justify-center h-full text-center bg-white rounded-xl border border-gray-200 p-8",
            ),
        ),
        class_name="flex flex-col w-full h-full bg-gray-100 p-6 items-center justify-center",
    )