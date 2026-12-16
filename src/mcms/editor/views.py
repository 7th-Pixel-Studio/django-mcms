import json
from pathlib import Path
from uuid import UUID

from django.apps import apps
from django.contrib.auth.mixins import UserPassesTestMixin
from django.db import models
from django.http import JsonResponse
from django.shortcuts import render
from django.views import View
from django.views.decorators.http import require_POST

from mcms.core.events import Severity, format_exception_traceback
from mcms.data.contexts.base import DataContext, DataContextType
from mcms.design.styles.style import Style
from mcms.design.theme import Theme
from mcms.pages.enums import PageStatus
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree


def get_editor_plugins():
    """
    Applies root div, layout, main theme style and all plugins including js files
    """
    main_app = apps.get_app_config("mcms").runtime

    plugins = [
        *[
            file
            for file in main_app.plugin_manager.load_js_file_list(
                is_editor=True,
                is_static=False,
                is_relative=True,
                relative_to=Path(apps.get_app_config("mcms_editor").path) / "static",
            )
        ]
    ]

    return plugins


@require_POST
def perform_layout_operation(request, layout_id):
    data = json.loads(request.body)

    operation = data.get("operation")

    main_application = apps.get_app_config("mcms").runtime
    events = main_application.page_editor_event_collector
    layout_repository = main_application.layout_manager.layout_repository
    prev_count = events.count()

    layout = layout_repository.get(identifier=layout_id)

    tree = layout.render_tree

    event = None

    try:
        apply_tree_operation(tree, operation, data)
    except Exception as e:
        event = events.emit(
            severity=Severity.ERROR,
            code="tree_operation_failed",
            message=str(e),
            operation=operation,
            details=str(data),
            traceback=format_exception_traceback(e),
        )

    to_publish = False
    try:
        main_application.layout_manager.update(layout)
    except Exception as e:
        event = events.emit(
            severity=Severity.ERROR,
            code="page_save_failed",
            message=str(e),
            operation="save_page",
            details=str(data),
            traceback=format_exception_traceback(e),
        )

    serialized_state = {}

    try:
        serialized_state = serialize_editor_state(
            layout.render_tree, None, PageStatus.PUBLISHED.value, to_publish=to_publish
        )
    except Exception as e:
        event = events.emit(
            severity=Severity.ERROR,
            code="page_serialization_failed",
            message=str(e),
            operation="serialize_editor_state",
            details=str(data),
            traceback=format_exception_traceback(e),
        )

    post_count = events.count()

    if not event and (post_count == prev_count):
        events.emit(
            severity=Severity.SUCCESS,
            code="tree_operation_succeeded",
            message="Tree operation completed successfully.",
            operation=f"perform_tree_operation[{data.get('operation')}]",
        )

    serialized_state["events"] = events.serialize(include_traceback=True)

    return JsonResponse(serialized_state, status=200)


@require_POST
def perform_theme_operation(request, theme_id):
    data = json.loads(request.body)
    main_application = apps.get_app_config("mcms").runtime

    theme = main_application.design_manager.importer.import_dict(data.get("theme"))
    events = main_application.theme_editor_event_collector

    event = None

    try:
        apply_theme_operations(theme, data, theme_id)
    except Exception as e:
        event = events.emit(
            severity=Severity.ERROR,
            code="theme_operation_failed",
            message=str(e),
            operation=data.get("section"),
            details=str(data),
            traceback=format_exception_traceback(e),
        )

    serialized_theme_state = {}
    try:
        serialized_theme_state = serialize_theme_state(theme)
    except Exception as e:
        event = events.emit(
            severity=Severity.ERROR,
            code="theme_serialization_failed",
            message=str(e),
            operation="serialize_theme_state",
            details=str(data),
            traceback=format_exception_traceback(e),
        )

    if not event:
        events.emit(
            severity=Severity.SUCCESS,
            code="theme_operation_succeeded",
            message="Theme validation completed successfully.",
            operation=f"perform_theme_operation[{data.get('section')}]",
        )

    serialized_theme_state["events"] = events.serialize(include_traceback=True)

    return JsonResponse(serialized_theme_state, status=200)


def apply_theme_operations(theme: Theme, data, theme_id: str):
    section = data.get("section")
    identifier = data.get("identifier")

    main_application = apps.get_app_config("mcms").runtime

    if section == "token":
        token_registry = theme.tokens
        token = main_application.design_manager.importer.import_token(
            identifier, data.get("token")
        )
        token_registry.update(identifier, token)

    elif section == "breakpoint":
        breakpoint_registry = theme.breakpoints

        breakpoint = main_application.design_manager.importer.import_breakpoint(
            identifier, data.get("breakpoint")
        )
        breakpoint_registry.update(identifier, breakpoint)

    elif section == "style":
        style_registry = theme.styles

        style = main_application.design_manager.importer.import_style(data.get("style"))
        style_registry.update(identifier, style)

    elif section == "save":
        new_theme = main_application.design_manager.importer.import_dict(
            data.get("theme")
        )
        id = UUID(theme_id)
        main_application.theme_repository.update_theme(id, new_theme)

    elif section == "token_add":
        token_registry = theme.tokens
        token = main_application.design_manager.importer.import_token(
            identifier, data.get("token")
        )
        token_registry.register(token)

    elif section == "style_add":
        style_registry = theme.styles
        style = main_application.design_manager.importer.import_style(data.get("style"))
        style_registry.register(identifier, style)


def serialize_theme_state(theme):
    main_application = apps.get_app_config("mcms").runtime

    design_context = main_application.design_manager.create_context(theme)

    return {
        "theme": main_application.design_manager.exporter.export_dict(theme),
        "css": design_context.compile(),
    }


@require_POST
def perform_tree_operation(request, page_id):
    data = json.loads(request.body)

    operation = data.get("operation")

    main_application = apps.get_app_config("mcms").runtime
    events = main_application.page_editor_event_collector
    prev_count = events.count()

    page = main_application.page_repository.get_by_id(
        page_id=page_id,
        status=None,
    )

    tree = page.render_tree

    event = None

    try:
        apply_tree_operation(tree, operation, data)
    except Exception as e:
        event = events.emit(
            severity=Severity.ERROR,
            code="tree_operation_failed",
            message=str(e),
            operation=operation,
            details=str(data),
            traceback=format_exception_traceback(e),
        )

    to_publish = False
    try:
        layout = data["layout"]
        page.layout = layout
        main_application.page_repository.update_version(page)

        if operation == "publish":
            to_publish = True
            main_application.page_repository.publish(page_id)
    except Exception as e:
        event = events.emit(
            severity=Severity.ERROR,
            code="page_save_failed",
            message=str(e),
            operation="save_page",
            details=str(data),
            traceback=format_exception_traceback(e),
        )

    serialized_state = {}

    try:
        serialized_state = serialize_editor_state(
            page.render_tree, page.layout, page.status.value, to_publish=to_publish
        )
    except Exception as e:
        event = events.emit(
            severity=Severity.ERROR,
            code="page_serialization_failed",
            message=str(e),
            operation="serialize_editor_state",
            details=str(data),
            traceback=format_exception_traceback(e),
        )

    post_count = events.count()

    if not event and (post_count == prev_count):
        events.emit(
            severity=Severity.SUCCESS,
            code="tree_operation_succeeded",
            message="Tree operation completed successfully.",
            operation=f"perform_tree_operation[{data.get('operation')}]",
        )

    serialized_state["events"] = events.serialize(include_traceback=True)

    return JsonResponse(serialized_state, status=200)


def get_model_structure(model: type[models.Model]) -> dict[str, object]:
    fields: dict[str, object] = {}

    for field in model._meta.get_fields():
        if not field.concrete:
            continue

        fields[field.name] = {
            "type": field.get_internal_type(),
        }

    return fields


def serialize_editor_state(render_tree, layout, page_status, to_publish=False):
    children_mapping = {
        str(parent): [str(id) for id in child]
        for parent, child in render_tree.children_mapping.items()
    }
    parent_mapping = {
        str(child): str(parent) for child, parent in render_tree.parent_mapping.items()
    }

    main_application = apps.get_app_config("mcms").runtime

    html = main_application.renderer.render(
        render_tree,
        main_application.design_context,
        event_collector=main_application.page_editor_event_collector,
    )

    is_published = to_publish if to_publish else page_status == PageStatus.PUBLISHED

    return {
        "nodes": render_tree.nodes.serialize(),
        "children_mapping": children_mapping,
        "parent_mapping": parent_mapping,
        "html": html,
        "root_node": render_tree.root_id,
        "published": is_published,
        "selected_layout": layout,
    }


def apply_tree_operation(tree, operation, data):
    if operation == "add_child":
        registry = apps.get_app_config("mcms").runtime.component_registry
        component = registry.get(data["componentId"])
        default_values = {
            key: value.default
            for key, value in component.fields.items()
            if value.default is not None and key != "id"
        }
        new_node = RenderNode(data["componentId"], values=default_values)
        tree.add_child(
            parent_id=UUID(data["parentId"]),
            child=new_node,
        )

    elif operation == "add_template":
        template_registry = apps.get_app_config("mcms_templates").template_registry
        template = template_registry.get(data["template"])
        tree.insert_tree(parent_id=UUID(data["parentId"]), tree=template.tree)

    elif operation == "update_node":
        node = tree.get_node(UUID(data["nodeId"]))
        node.values = {**node.values, **data["nodeValues"]}
        new_style = data.get("style", node.style)

        if new_style:
            extends = new_style.get("extends", None)
            updated_style = Style(
                properties=new_style.get("properties", {}),
                states=new_style.get("states", {}),
                responsive=new_style.get("responsive", {}),
                effects=new_style.get("effects", ()),
                animations=new_style.get("animations", ()),
                extends=extends if extends else None,
            )

            node.style = updated_style
        else:
            node.style = None

        ctx = data["dataContext"]
        if ctx:
            node.data_context = DataContext(
                type=DataContextType(ctx["type"]),
                source=ctx["source"],
                context=ctx["context"],
                query=ctx["query"],
            )
        else:
            node.data_context = None

    elif operation == "remove":
        tree.remove(
            node_id=UUID(data["nodeId"]),
        )

    elif operation == "move":
        tree.move(
            node_id=UUID(data["nodeId"]),
            new_parent_id=UUID(data["newParentId"]),
        )

    elif operation == "reorder":
        tree.reorder(
            node_id=UUID(data["nodeId"]),
            index=data["index"],
        )

    elif operation == "save" or operation == "publish":
        return

    else:
        raise ValueError(f"Unknown tree operation: {operation}")


class ThemeEditorView(UserPassesTestMixin, View):
    template_name = "mcms_editor/theme_editor.html"
    login_url = "/admin/login/"

    def test_func(self):
        return self.request.user.is_staff

    def get(self, request, theme_id: str):
        main_application = apps.get_app_config("mcms").runtime

        theme = main_application.theme_repository.get_by_id(theme_id=theme_id)

        title = theme.name

        test_page = main_application.test_page

        html = main_application.renderer.render(
            test_page,
            main_application.design_context,
            event_collector=main_application.theme_editor_event_collector,
        )

        design_context = main_application.design_manager.create_context(theme)

        main_application.theme_editor_event_collector.clear()

        return render(
            request,
            self.template_name,
            {
                "title": title,
                "html": html,
                "theme_css": design_context.compile(),
                "theme_id": theme.id,
                "theme": main_application.design_manager.exporter.export_dict(theme),
                "theme_update_link": "/admin/editor/theme/",
                "events": main_application.theme_editor_event_collector.serialize(
                    include_traceback=True
                ),
            },
        )


class PageEditorView(UserPassesTestMixin, View):
    template_name = "mcms_editor/page_editor.html"
    login_url = "/admin/login/"

    def test_func(self):
        return self.request.user.is_staff

    def get(self, request, page_id: str):
        main_application = apps.get_app_config("mcms").runtime

        page = main_application.page_repository.get_by_id(
            page_id=page_id,
            status=None,
        )

        is_published = page.status == PageStatus.PUBLISHED

        if is_published:
            page.status = PageStatus.DRAFT
            main_application.page_repository.save_version(page)

        main_application.page_editor_event_collector.clear()
        layout_options = [
            identifier
            for identifier, layout in main_application.layout_manager.layout_registry.items()
        ]
        selected_layout = page.layout

        (
            html,
            nodes,
            components,
            children_mapping,
            parent_mapping,
            data_mapping,
            templates,
            data_context_types,
        ) = load_editor_context(main_application, page.render_tree)

        # html = main_application.renderer.render(
        #     page.render_tree,
        #     main_application.design_context,
        #     event_collector=main_application.page_editor_event_collector
        # )

        # nodes = page.render_tree.nodes.serialize()
        # components = main_application.component_registry.serialize()
        # children_mapping = { str(parent): [str(id) for id in child] for parent, child in page.render_tree.children_mapping.items()}
        # parent_mapping = { str(child): str(parent) for child, parent in page.render_tree.parent_mapping.items()}
        # data_mapping = { key: get_model_structure(value) for key, value in main_application.data_registry.items()}

        # templates = apps.get_app_config("mcms_templates").template_registry

        # data_context_types = [
        #     ["None", "None"],
        #     *[[context, context] for context in DataContextType]
        # ]

        return render(
            request,
            self.template_name,
            {
                "page": page,
                "page_id": page.id,
                "return_page": "Pages",
                "return_url": "admin:mcms_pages_pagemodel_changelist",
                "title": page.title,
                "html": html,
                "nodes": nodes,
                "components": components,
                "theme_css": main_application.design_context.compile(),
                "parent_mapping": parent_mapping,
                "children_mapping": children_mapping,
                "root_node": str(page.render_tree.root_id),
                "tree_operation_url": "/admin/editor/tree/",
                "published": is_published,
                "data_mapping": data_mapping,
                "templates": [template for template, _ in templates.items()],
                "events": main_application.page_editor_event_collector.serialize(
                    include_traceback=True
                ),
                "editor_plugins": get_editor_plugins(),
                "data_context_types": data_context_types,
                "layout_options": layout_options,
                "selected_layout": selected_layout,
            },
        )


class LayoutEditorView(UserPassesTestMixin, View):
    template_name = "mcms_editor/page_editor.html"
    login_url = "/admin/login/"

    def test_func(self):
        return self.request.user.is_staff

    def get(self, request, layout_id: str):
        main_application = apps.get_app_config("mcms").runtime

        layout = main_application.layout_manager.layout_repository.get_by_id(
            layout_id=layout_id,
        )

        is_published = True
        layout_options = []
        selected_layout = None

        (
            html,
            nodes,
            components,
            children_mapping,
            parent_mapping,
            data_mapping,
            templates,
            data_context_types,
        ) = load_editor_context(main_application, layout.render_tree)

        return render(
            request,
            self.template_name,
            {
                "page": layout,
                "page_id": layout.identifier,
                "return_page": "Layouts",
                "title": layout.name,
                "html": html,
                "nodes": nodes,
                "components": components,
                "theme_css": main_application.design_context.compile(),
                "parent_mapping": parent_mapping,
                "children_mapping": children_mapping,
                "root_node": str(layout.render_tree.root_id),
                "tree_operation_url": "/admin/editor/layout/",
                "published": is_published,
                "data_mapping": data_mapping,
                "templates": [template for template, _ in templates.items()],
                "events": main_application.page_editor_event_collector.serialize(
                    include_traceback=True
                ),
                "editor_plugins": get_editor_plugins(),
                "data_context_types": data_context_types,
                "layout_options": layout_options,
                "selected_layout": selected_layout,
            },
        )


def load_editor_context(main_application, render_tree: RenderTree):
    main_application.page_editor_event_collector.clear()

    html = main_application.renderer.render(
        render_tree,
        main_application.design_context,
        event_collector=main_application.page_editor_event_collector,
    )

    nodes = render_tree.nodes.serialize()
    components = main_application.component_registry.serialize()
    children_mapping = {
        str(parent): [str(id) for id in child]
        for parent, child in render_tree.children_mapping.items()
    }
    parent_mapping = {
        str(child): str(parent) for child, parent in render_tree.parent_mapping.items()
    }
    data_mapping = {
        key: get_model_structure(value)
        for key, value in main_application.data_registry.items()
    }

    templates = apps.get_app_config("mcms_templates").template_registry

    data_context_types = [
        ["None", "None"],
        *[[context, context] for context in DataContextType],
    ]

    return (
        html,
        nodes,
        components,
        children_mapping,
        parent_mapping,
        data_mapping,
        templates,
        data_context_types,
    )
