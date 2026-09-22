from django.shortcuts import render
from django.views import View
from django.apps import apps
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from uuid import UUID
from django.db import models

import json

from django.contrib.auth.mixins import UserPassesTestMixin

from mcms_render import RenderNode
from mcms_pages.enums import PageStatus
from mcms_data import DataContext, DataContextType

from mcms_design.theme import Theme

@require_POST
def perform_theme_operation(request, theme_id):
    data = json.loads(request.body)
    main_application = apps.get_app_config("mcms").runtime

    theme = main_application.design_manager.importer.import_dict(data.get("theme"))
    # theme = main_application.theme_repository.get_by_id(theme_id=theme_id)

    apply_theme_operations(theme, data)

    return JsonResponse(serialize_theme_state(theme))

def apply_theme_operations(theme: Theme, data):
    section = data.get("section")
    identifier = data.get("identifier")

    main_application = apps.get_app_config("mcms").runtime

    if section == "token":
        token_registry = theme.tokens
        token = main_application.design_manager.importer.import_token(identifier, data.get("token"))
        token_registry.update(identifier, token)

    elif section == "breakpoint":
        breakpoint_registry = theme.breakpoints
        
        breakpoint = main_application.design_manager.importer.import_breakpoint(identifier, data.get("breakpoint"))
        breakpoint_registry.update(identifier, breakpoint)

    elif section == "style":
        style_registry = theme.styles
                
        style = main_application.design_manager.importer.import_style(data.get("style"))
        style_registry.update(identifier, style)

    elif section == 'save':
        new_theme = main_application.design_manager.importer.import_dict(data.get("theme"))
        id = UUID(data.get("id"))
        main_application.theme_repository.update_theme(id, new_theme)

    elif section == "token_add":
        token_registry = theme.tokens
        token = main_application.design_manager.importer.import_token(identifier, data.get("token"))
        token_registry.register(token)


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
    
    page = main_application.page_repository.get_by_id(
        page_id=page_id,
        status=None,
    )

    tree = page.render_tree

    apply_tree_operation(tree, operation, data)

    main_application.page_repository.update_version(page)
    to_publish = False

    if (operation == "publish"):
        main_application.page_repository.publish(page_id)

    return JsonResponse(serialize_editor_state(page, to_publish))

def get_model_structure(model: type[models.Model]) -> dict[str, object]:
    fields: dict[str, object] = {}

    for field in model._meta.get_fields():
        if not field.concrete:
            continue

        fields[field.name] = {
            "type": field.get_internal_type(),
        }

    return fields

def serialize_editor_state(page, to_publish = False):
    children_mapping = { str(parent): [str(id) for id in child] for parent, child in page.render_tree.children_mapping.items()}
    parent_mapping = { str(child): str(parent) for child, parent in page.render_tree.parent_mapping.items()}

    main_application = apps.get_app_config("mcms").runtime

    html = main_application.renderer.render(
        page.render_tree,
        main_application.design_context,
    )

    is_published = to_publish if to_publish else page.status.value == PageStatus.PUBLISHED
    
    return {
        "nodes": page.render_tree.nodes.serialize(),
        "children_mapping": children_mapping,
        "parent_mapping": parent_mapping,
        "html": html,
        "root_node": page.render_tree.root_id,
        "published": is_published
    }

def apply_tree_operation(tree, operation, data):
    if operation == "add_child":
        registry = apps.get_app_config("mcms").runtime.component_registry
        component = registry.get(data["componentId"])
        default_values = {key: value.default for key, value in component.fields.items() if value.default != None and key != 'id' }
        new_node = RenderNode(data["componentId"], values=default_values)
        tree.add_child(
            parent_id=UUID(data["parentId"]),
            child=new_node,
        )

    elif operation == "add_template":
        template_registry = apps.get_app_config("mcms_templates").template_registry
        template = template_registry.get(data["template"])
        tree.insert_tree(
            parent_id=UUID(data["parentId"]),
            tree=template.tree
        )

    elif operation == "update_node":
        node = tree.get_node(UUID(data["nodeId"]))
        node.values = {**node.values, **data["nodeValues"]}
        ctx = data["dataContext"]
        if (ctx):
            node.data_context = DataContext(type=DataContextType(ctx["type"]), source=ctx["source"], context=ctx["context"], query=ctx["query"])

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

    elif operation == "save" or operation == 'publish':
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

        theme = main_application.theme_repository.get_by_id(
            theme_id=theme_id
        )

        title = theme.name

        test_page = main_application.test_page

        html = main_application.renderer.render(
            test_page,
            main_application.design_context,
        )

        design_context = main_application.design_manager.create_context(theme)

        return render(
            request,
            self.template_name,
            {
                "title": title,
                "html": html,
                "theme_css": design_context.compile(),
                "theme_id": theme.id,
                "theme": main_application.design_manager.exporter.export_dict(theme),
                "theme_update_link": "/admin/editor/theme/"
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

        html = main_application.renderer.render(
            page.render_tree,
            main_application.design_context,
        )

        nodes = page.render_tree.nodes.serialize()
        components = main_application.component_registry.serialize()
        children_mapping = { str(parent): [str(id) for id in child] for parent, child in page.render_tree.children_mapping.items()}
        parent_mapping = { str(child): str(parent) for child, parent in page.render_tree.parent_mapping.items()}
        data_mapping = { key: get_model_structure(value) for key, value in main_application.data_registry.items()}

        templates = apps.get_app_config("mcms_templates").template_registry

        return render(
            request,
            self.template_name,
            {
                "page": page,
                "page_id": page.id,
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
                "templates":[template for template, _ in templates.items()],
            },
        )