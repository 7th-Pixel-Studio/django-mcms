"""Storing and reading shared sections."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from django.db import IntegrityError, transaction
from django.utils import timezone

from mcms.render.serialization import RenderTreeSerializer
from mcms.render.tree import RenderTree
from mcms.sections.exceptions import SectionError, SectionNotFoundError
from mcms.sections.models.section import SharedSectionModel
from mcms.sections.section import SharedSection, new_section_tree

_serializer = RenderTreeSerializer()


def _tree(stored: Any) -> RenderTree | None:
    """Return the tree stored as ``stored`` (JSON text), or ``None``."""
    if stored is None:
        return None
    return _serializer.from_json(str(stored))


def _to_domain(model: SharedSectionModel) -> SharedSection:
    """Return the section stored in ``model``."""
    draft = _tree(model.draft_tree)
    assert draft is not None  # the column is not nullable
    return SharedSection(
        id=model.id,
        site_id=model.site_id,
        identifier=model.identifier,
        name=model.name,
        draft_tree=draft,
        published_tree=_tree(model.published_tree),
        published_at=model.published_at,
    )


class SectionRepository:
    """Create, read, save and publish shared sections."""

    def create(
        self,
        *,
        site_id: int,
        identifier: str,
        name: str,
        tree: RenderTree | None = None,
    ) -> SharedSection:
        """
        Store a new, unpublished section (an empty container by default).

        Raises
        ------
        SectionError
            If the site already has a section with this identifier.
        """
        try:
            with transaction.atomic():
                model = SharedSectionModel.objects.create(
                    site_id=site_id,
                    identifier=identifier,
                    name=name,
                    draft_tree=_serializer.to_json(tree or new_section_tree()),
                )
        except IntegrityError as error:
            raise SectionError(
                f"This site already has a shared section {identifier!r}."
            ) from error
        return _to_domain(model)

    def get_by_id(self, section_id: UUID | str) -> SharedSection:
        """Return a section; raise :class:`SectionNotFoundError` if there is none."""
        model = SharedSectionModel.objects.filter(pk=section_id).first()
        if model is None:
            raise SectionNotFoundError(f"Shared section {section_id} does not exist.")
        return _to_domain(model)

    def get(self, site_id: int, identifier: str) -> SharedSection | None:
        """Return the site's section ``identifier``, or ``None``."""
        model = SharedSectionModel.objects.filter(
            site_id=site_id, identifier=identifier
        ).first()
        return _to_domain(model) if model is not None else None

    def all(self, site_id: int) -> list[SharedSection]:
        """Return the site's sections, by name."""
        return [
            _to_domain(model)
            for model in SharedSectionModel.objects.filter(site_id=site_id)
        ]

    def published_tree(self, site_id: int, identifier: str) -> RenderTree | None:
        """Return the published tree of the site's section, or ``None``."""
        stored = (
            SharedSectionModel.objects.filter(site_id=site_id, identifier=identifier)
            .values_list("published_tree", flat=True)
            .first()
        )
        return _tree(stored)

    def save_draft(self, section: SharedSection) -> SharedSection:
        """Store the section's draft tree and name."""
        updated = SharedSectionModel.objects.filter(pk=section.id).update(
            name=section.name,
            draft_tree=_serializer.to_json(section.draft_tree),
            updated_at=timezone.now(),
        )
        if not updated:
            raise SectionNotFoundError(f"Shared section {section.id} does not exist.")
        return section

    @transaction.atomic
    def publish(self, section_id: UUID | str) -> SharedSection:
        """
        Make the draft what pages show, and update their search text.

        Every page of the site that places the section is shown with the new
        version at once; the search text of its published version is rebuilt.
        """
        model = (
            SharedSectionModel.objects.select_for_update().filter(pk=section_id).first()
        )
        if model is None:
            raise SectionNotFoundError(f"Shared section {section_id} does not exist.")
        model.published_tree = model.draft_tree
        model.published_at = timezone.now()
        model.save(update_fields=["published_tree", "published_at", "updated_at"])
        section = _to_domain(model)

        from mcms.sections.usages import reindex_pages_using

        reindex_pages_using(section.site_id, section.identifier)
        return section

    def has_unpublished_changes(self, section: SharedSection) -> bool:
        """Whether the draft differs from what pages show (or was never published)."""
        if section.published_tree is None:
            return True
        return _serializer.to_json(section.draft_tree) != _serializer.to_json(
            section.published_tree
        )
