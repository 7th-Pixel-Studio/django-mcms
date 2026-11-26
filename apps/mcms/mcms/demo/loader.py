from pathlib import Path

from mcms_pages import Page, PageStatus


DEMO_DIRECTORY = Path(__file__).resolve().parent / "demo"

def load_demo_data(runtime  ):
        DEMO_THEME_PATH = DEMO_DIRECTORY / "theme.json"

        runtime.design_context = runtime.design_manager.load_theme(DEMO_THEME_PATH)

        DEMO_PAGE_PATH = DEMO_DIRECTORY / "site.json"

        test_page = runtime.serializer.from_file(DEMO_PAGE_PATH)

        DEMO_LAYOUT_PATH = DEMO_DIRECTORY / "layout.json"

        test_layout = runtime.serializer.from_file(DEMO_LAYOUT_PATH)

        try:
            runtime.theme_repository.get(identifier="default")
        except Exception:
            runtime.theme_repository.create(runtime.design_context.theme)

        try:
            runtime.theme_repository.get_active()
        except Exception:
            default_theme = runtime.theme_repository.get_default()
            runtime.theme_repository.set_active(theme_id=default_theme.id)

        try:
            if not runtime.layout_manager.layout_repository.get("demo"):
                runtime.layout_manager.create_new("Demo", "demo", test_layout)
        except Exception:
            pass

        try:

            page = Page(
                identifier="demo",
                title="Demo",
                slug="demo",
                path="/demo",
                render_tree=test_page,
                status=PageStatus.DRAFT,
                metadata={},
                layout="demo",
            )
            runtime.page_repository.create(page=page)
        except Exception:
            pass