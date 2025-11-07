import reflex as rx
from app.state import AppState


def timeline_item(frame_filename: str, index: int) -> rx.Component:
    """A single thumbnail in the timeline."""
    timestamp = index / AppState._frame_rate_value
    return rx.el.div(
        rx.el.div(
            rx.image(
                src=rx.get_upload_url(frame_filename),
                class_name="h-16 w-28 object-cover rounded-md border-2 transition-all",
                style={
                    "border_color": rx.cond(
                        AppState.current_frame_index == index, "#3b82f6", "transparent"
                    )
                },
            ),
            rx.el.div(class_name="h-4 w-full bg-blue-200 mt-1 rounded-sm"),
            rx.el.div(
                rx.el.p(
                    index.to_string(),
                    class_name="text-xs font-bold text-white bg-black/50 px-1 rounded",
                ),
                rx.el.p(
                    (timestamp // 60).to_string() + ":" + (timestamp % 60).to_string(),
                    class_name="text-xs font-mono text-white bg-black/50 px-1 rounded",
                ),
                class_name="absolute bottom-1 left-1 right-1 flex justify-between items-center",
            ),
            class_name="relative",
        ),
        on_click=lambda: AppState.seek_timeline(index),
        class_name="cursor-pointer flex-shrink-0",
    )


def playhead() -> rx.Component:
    """The red line indicating the current playback position."""
    playhead_position = AppState.current_frame_index * (112 + 8)
    return rx.el.div(
        class_name="absolute top-0 bottom-0 w-0.5 bg-red-500 z-10",
        style={"left": f"{playhead_position}px"},
    )


def timeline_view() -> rx.Component:
    """The timeline view with thumbnails and a playhead."""
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.foreach(
                    AppState.recorded_frames,
                    lambda frame_filename, index: timeline_item(frame_filename, index),
                ),
                playhead(),
                class_name="relative flex items-center gap-2 h-full py-2",
            ),
            class_name="overflow-x-auto p-2 bg-gray-100 rounded-lg h-24",
        ),
        class_name="w-full mt-4",
    )