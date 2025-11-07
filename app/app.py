import reflex as rx
from app.state import AppState
from app.components.sidebar import sidebar
from app.views.recording import recording_view
from app.views.editor import editor_view
from app.views.export import export_view


def index() -> rx.Component:
    """The main entrypoint of the app."""
    return rx.el.main(
        rx.el.div(
            sidebar(),
            rx.el.div(
                rx.match(
                    AppState.current_page,
                    ("Recording", recording_view()),
                    ("Editor", editor_view()),
                    ("Export", export_view()),
                    recording_view(),
                ),
                class_name="flex-grow h-screen overflow-auto",
            ),
            class_name="flex h-screen w-screen bg-gray-50",
        ),
        class_name="font-['Poppins']",
    )


app = rx.App(
    theme=rx.theme(appearance="light"),
    head_components=[
        rx.el.link(rel="preconnect", href="https://fonts.googleapis.com"),
        rx.el.link(rel="preconnect", href="https://fonts.gstatic.com", cross_origin=""),
        rx.el.link(
            href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap",
            rel="stylesheet",
        ),
    ],
)
app.add_page(index)