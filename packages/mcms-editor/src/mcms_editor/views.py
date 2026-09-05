from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render
from django.views import View
from django.apps import apps

from django.contrib.auth.mixins import UserPassesTestMixin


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
        )

        nodes = page.render_tree.nodes.serialize()
        components = main_application.component_registry.serialize()

        return render(
            request,
            self.template_name,
            {
                "page": page,
                "page_id": page.id,
                "html": html,
                "nodes": nodes,
                "components": components,
            },
        )