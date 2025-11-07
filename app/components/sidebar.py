import reflex as rx
from app.state import AppState


def nav_item(item: dict[str, str], is_active: rx.Var[bool]) -> rx.Component:
    """A single navigation item in the sidebar."""
    return rx.el.a(
        rx.el.div(
            rx.icon(tag=item["icon"], class_name="h-5 w-5"),
            rx.el.span(item["name"], class_name="ml-3 font-medium text-sm"),
            class_name=rx.cond(
                is_active,
                "flex items-center px-3 py-2 rounded-lg bg-blue-100 text-blue-700",
                "flex items-center px-3 py-2 rounded-lg text-gray-600 hover:bg-gray-100 hover:text-gray-900",
            ),
        ),
        on_click=lambda: AppState.set_page(item["name"]),
        href="#",
        class_name="transition-colors duration-200",
    )


def sidebar() -> rx.Component:
    """The main sidebar component for navigation."""
    return rx.el.aside(
        rx.el.div(
            rx.el.div(
                rx.icon(tag="clapperboard", class_name="h-8 w-8 text-blue-600"),
                rx.el.span(
                    "ScreenFlow", class_name="text-xl font-semibold text-gray-800 ml-2"
                ),
                class_name="flex items-center h-16 px-4 border-b border-gray-200",
            ),
            rx.el.nav(
                rx.el.div(
                    rx.foreach(
                        AppState.nav_items,
                        lambda item: nav_item(
                            item, AppState.current_page == item["name"]
                        ),
                    ),
                    class_name="flex flex-col gap-1",
                ),
                class_name="p-4",
            ),
            rx.el.div(
                rx.el.div(
                    rx.image(
                        src="https://api.dicebear.com/9.x/initials/svg?seed=User",
                        class_name="h-10 w-10 rounded-full",
                    ),
                    rx.el.div(
                        rx.el.p(
                            "Alexandre",
                            class_name="font-semibold text-sm text-gray-800",
                        ),
                        rx.el.p("alex@example.com", class_name="text-xs text-gray-500"),
                        class_name="ml-3",
                    ),
                    class_name="flex items-center p-4",
                ),
                class_name="mt-auto border-t border-gray-200",
            ),
            class_name="flex flex-col h-full",
        ),
        class_name="w-64 border-r border-gray-200 bg-white flex flex-col shrink-0",
    )