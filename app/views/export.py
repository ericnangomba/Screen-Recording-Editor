import reflex as rx
from app.state import AppState


def export_view() -> rx.Component:
    """The main view for exporting the final video."""
    return rx.el.div(
        rx.cond(
            AppState.total_frames > 0,
            rx.el.div(
                rx.el.h2("Export Video", class_name="text-2xl font-bold text-gray-800"),
                rx.el.p(
                    "Configure and export your masterpiece.",
                    class_name="text-gray-500 mb-6",
                ),
                rx.el.div(
                    rx.el.div(
                        class_name="bg-blue-600 h-2 rounded-full",
                        style={"width": AppState.export_progress.to_string() + "%"},
                    ),
                    class_name="w-full bg-gray-200 rounded-full h-2 mb-4",
                ),
                rx.el.button(
                    "Export Video",
                    on_click=AppState.start_export,
                    is_loading=AppState.export_progress > 0,
                    class_name="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors",
                ),
                class_name="bg-white p-8 rounded-lg shadow-md w-full max-w-2xl text-center",
            ),
            rx.el.div(
                rx.icon(tag="upload", class_name="h-16 w-16 text-gray-400"),
                rx.el.p(
                    "Export Video", class_name="mt-4 text-lg font-medium text-gray-600"
                ),
                rx.el.p(
                    "Your recorded video will be available for export here.",
                    class_name="mt-1 text-sm text-gray-500",
                ),
                class_name="flex flex-col items-center justify-center h-full text-center bg-white rounded-xl border border-gray-200 p-8",
            ),
        ),
        class_name="flex flex-col w-full h-full bg-gray-100 p-6 items-center justify-center",
    )