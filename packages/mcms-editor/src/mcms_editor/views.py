from django.shortcuts import render
from django.views import View
from django.apps import apps
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from uuid import UUID

import json

from django.contrib.auth.mixins import UserPassesTestMixin

from mcms_render import RenderNode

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

    return JsonResponse(serialize_editor_state(page))

def serialize_editor_state(page):
    children_mapping = { str(parent): [str(id) for id in child] for parent, child in page.render_tree.children_mapping.items()}
    parent_mapping = { str(child): str(parent) for child, parent in page.render_tree.parent_mapping.items()}

    main_application = apps.get_app_config("mcms").runtime

    html = main_application.renderer.render(
        page.render_tree,
        main_application.design_context,
    )    
    
    return {
        "nodes": page.render_tree.nodes.serialize(),
        "children_mapping": children_mapping,
        "parent_mapping": parent_mapping,
        "html": html,
        "root_node": page.render_tree.root_id,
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

    elif operation == "update_node":
        node = tree.get_node(data["nodeId"])
        node.values = {**node.values, **data["nodeValues"]}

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

    else:
        raise ValueError(f"Unknown tree operation: {operation}")


class PageEditorView(UserPassesTestMixin, View):
    template_name = "mcms_editor/editor.html"
    login_url = "/admin/login/"

    def test_func(self):
        return self.request.user.is_staff

    def get(self, request, page_id: str):
        main_application = apps.get_app_config("mcms").runtime

        page = main_application.page_repository.get_by_id(
            page_id=page_id,
            status=None,
        )

        html = main_application.renderer.render(
            page.render_tree,
            main_application.design_context,
        )

        nodes = page.render_tree.nodes.serialize()
        components = main_application.component_registry.serialize()
        children_mapping = { str(parent): [str(id) for id in child] for parent, child in page.render_tree.children_mapping.items()}
        parent_mapping = { str(child): str(parent) for child, parent in page.render_tree.parent_mapping.items()}

        return render(
            request,
            self.template_name,
            {
                "page": page,
                "page_id": page.id,
                "html": html,
                "nodes": nodes,
                "components": components,
                "theme_css": main_application.design_context.compile(),
                "parent_mapping": parent_mapping,
                "children_mapping": children_mapping,
                "root_node": str(page.render_tree.root_id),
                "tree_operation_url": "/admin/editor/tree/",
            },
        )