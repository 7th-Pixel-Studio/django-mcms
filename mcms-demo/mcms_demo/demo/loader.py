from pathlib import Path

from django.db.utils import IntegrityError

from mcms.pages import Page, PageStatus

DEMO_DIRECTORY = Path(__file__).resolve().parent


def load_demo_data(runtime, distinction: str = ""):
    DEMO_THEME_PATH = (
        DEMO_DIRECTORY / f"theme{'-' + distinction if distinction != '' else ''}.json"
    )

    runtime.design_context = runtime.design_manager.load_theme(DEMO_THEME_PATH)

    DEMO_PAGE_PATH = (
        DEMO_DIRECTORY / f"site{'-' + distinction if distinction != '' else ''}.json"
    )

    test_page = runtime.serializer.from_file(DEMO_PAGE_PATH)

    DEMO_LAYOUT_PATH = (
        DEMO_DIRECTORY / f"layout{'-' + distinction if distinction != '' else ''}.json"
    )

    test_layout = runtime.serializer.from_file(DEMO_LAYOUT_PATH)

    try:
        runtime.theme_repository.create(runtime.design_context.theme)
    except IntegrityError:
        pass

    default_theme = runtime.theme_repository.get_default()
    runtime.theme_repository.set_active(theme_id=default_theme.id)

    try:
        if not runtime.layout_manager.layout_repository.get(
            "demo" if distinction == "" else distinction
        ):
            runtime.layout_manager.create_new(
                "demo" if distinction == "" else distinction,
                "demo" if distinction == "" else distinction,
                test_layout,
            )
    except Exception:
        pass

    try:
        page = Page(
            identifier="demo" if distinction == "" else distinction,
            title="demo" if distinction == "" else distinction,
            slug="demo" if distinction == "" else distinction,
            path="/demo" if distinction == "" else f"/{distinction}",
            render_tree=test_page,
            status=PageStatus.DRAFT,
            metadata={},
            layout="demo" if distinction == "" else distinction,
        )
        runtime.test_page = page
        runtime.page_repository.create(page=page)
    except Exception:
        pass
