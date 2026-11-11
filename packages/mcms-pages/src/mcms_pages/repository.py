"""
Persistence repository for MCMS pages.

The PageRepository provides the persistence boundary between the MCMS
Page domain object and Django's ORM.

PageVersionModel remains an implementation detail of this repository.
Callers work exclusively with Page objects and PageStatus values.
"""
from uuid import UUID, uuid4

from django.db import transaction

from mcms_pages.enums import PageStatus
from mcms_pages.mapping import page_model_to_domain
from mcms_pages.models.pages import PageModel, PageVersionModel
from mcms_pages.page import Page
from mcms_render import RenderTreeSerializer
from mcms_pages.validation import validate_page

from mcms_pages.exceptions import PageRepositoryError
from django.utils import timezone


class PageRepository:
    """
    Repository responsible for persisting and retrieving MCMS pages.

    Page versions are deliberately hidden behind this repository.
    Callers request a Page using its desired lifecycle status.
    """

    render_tree_serializer = RenderTreeSerializer()

    def get(
        self,
        *,
        identifier: str,
        status: PageStatus,
    ) -> Page:
        """
        Retrieve a page by its stable identifier.

        Args:
            identifier:
                Stable page identifier.

            status:
                Version status to retrieve.

        Returns:
            The requested Page version.

        Raises:
            PageRepositoryError:
                If the page has no version with the requested status.
        """

        page_model = PageModel.objects.get(
            identifier=identifier,
        )

        page = page_model_to_domain(
            page_model=page_model,
            status=status,
        )

        if not page:
            raise PageRepositoryError(
                f"PageModel with identifier {identifier} Does not Exist"
            )

        return page

    def get_by_path(
        self,
        *,
        path: str,
        status: PageStatus,
    ) -> Page:
        """
        Retrieve a page by its URL path.

        Args:
            path:
                Absolute page path.

            status:
                Version status to retrieve.

        Returns:
            The requested Page version.

        Raises:
            PageRepositoryError:
                If the page has no version with the requested status.
        """

        page_model = PageModel.objects.get(
            path=path,
        )

        page = page_model_to_domain(
            page_model=page_model,
            status=status,
        )

        if not page:
            raise PageRepositoryError(
                f"PageModel with path {path} Does not Exist"
            )

        return page
        

    def get_by_id(
        self,
        *,
        page_id: UUID,
        status: PageStatus,
    ) -> Page:
        """
        Retrieve a page by its UUID.

        Args:
            page_id:
                Persistent page identifier.

            status:
                Version status to retrieve.

        Returns:
            The requested Page version.

        Raises:
            PageModel.DoesNotExist:
                If no page with the supplied UUID exists.

            PageRepositoryError:
                If the page has no version with the requested status.
        """

        page_model = PageModel.objects.get(
            id=page_id,
        )

        page = page_model_to_domain(
            page_model=page_model,
            status=status,
        )

        if not page:
            raise PageRepositoryError(
                f"PageModel with id {page_id} Does not Exist"
            )

        return page
        

    @transaction.atomic
    def create(
        self,
        page: Page,
    ) -> tuple[Page, PageModel]:
        """
        Persist a new Page and its initial version.

        The supplied Page must represent a draft. New pages begin their
        persisted lifecycle as version 1.

        Args:
            page:
                Page domain object to persist.

        Returns:
            The persisted Page.

        Raises:
            PageRepositoryError:
                If the supplied page is not a draft.
        """

        if page.status is not PageStatus.DRAFT:
            raise PageRepositoryError(
                "A new page must be persisted as a draft."
            )

        validate_page(page)

        page_model = PageModel.objects.create(
            id=page.id,
            identifier=page.identifier,
            title=page.title,
            slug=page.slug,
            path=page.path if page.path.endswith("/") else page.path + "/",
            layout=page.layout
        )

        PageVersionModel.objects.create(
            id=uuid4(),
            page=page_model,
            version_number=1,
            status=PageStatus.DRAFT.value,
            metadata=page.metadata,
            render_tree=self.render_tree_serializer.to_json(
                page.render_tree,
            ),
        )

        return page, page_model

    @transaction.atomic
    def update_version(
        self,
        page: Page
    ) -> Page:
        """
        Persist current version of an existing page.

        The supplied Page represents the complete content state that
        should become the updated persisted version.

        Args:
            page:
                Page domain object containing the new page state.

        Returns:
            The supplied Page after successful persistence.

        Raises:
            PageModel.DoesNotExist:
                If the page does not exist.

            PageRepositoryError:
                If the page status cannot be persisted.
        """
        if page.status is not PageStatus.DRAFT:
            self.save_version(page)

        validate_page(page)

        page_model = PageModel.objects.get(
            id=page.id,
        )

        PageModel.objects.filter(
            id=page.id
        ).update(
            layout=page.layout
        )

        latest_version = (
            PageVersionModel.objects
            .filter(page=page_model)
            .order_by("-version_number")
            .first()
        )

        if latest_version:
            PageVersionModel.objects.filter(
                id=latest_version.id
            ).update(
                render_tree=self.render_tree_serializer.to_json(
                    page.render_tree,
                )
            )
        
        return page

    @transaction.atomic
    def save_version(
        self,
        page: Page,
    ) -> Page:
        """
        Persist a new version of an existing page.

        The supplied Page represents the complete content state that
        should become the next persisted version.

        Args:
            page:
                Page domain object containing the new page state.

        Returns:
            The supplied Page after successful persistence.

        Raises:
            PageModel.DoesNotExist:
                If the page does not exist.

            PageRepositoryError:
                If the page status cannot be persisted.
        """

        if page.status is not PageStatus.DRAFT:
            raise PageRepositoryError(
                "save_version() can only persist draft pages."
            )

        validate_page(page)

        page_model = PageModel.objects.get(
            id=page.id,
        )

        PageModel.objects.filter(
            id=page.id
        ).update(
            layout=page.layout
        )

        latest_version = (
            PageVersionModel.objects
            .filter(page=page_model)
            .order_by("-version_number")
            .first()
        )

        next_version_number = (
            1
            if latest_version is None
            else latest_version.version_number + 1
        )

        PageVersionModel.objects.filter(
            page=page_model,
            status=PageStatus.DRAFT.value,
        ).update(
            status=PageStatus.ARCHIVED.value,
        )

        PageVersionModel.objects.create(
            id=uuid4(),
            page=page_model,
            version_number=next_version_number,
            status=page.status.value,
            metadata=page.metadata,
            render_tree=self.render_tree_serializer.to_json(
                page.render_tree,
            ),
        )

        return page

    @transaction.atomic
    def publish(
        self,
        page_id: UUID,
    ) -> Page:
        """
        Publish the current draft version of a page.

        The current published version, if one exists, is changed to
        archived status. The current draft becomes published.

        Args:
            page_id:
                Persistent identifier of the page.

        Returns:
            The newly published Page.

        Raises:
            PageModel.DoesNotExist:
                If the page does not exist.

            ValueError:
                If no draft version exists.
        """

        page_model = PageModel.objects.get(
            id=page_id,
        )

        PageModel.objects.filter(
            id=page.id
        ).update(
            layout=page.layout
        )

        draft = (
            PageVersionModel.objects
            .filter(
                page=page_model,
                status=PageStatus.DRAFT.value,
            )
            .first()
        )

        if draft is None:
            raise ValueError(
                "Cannot publish a page without a draft version."
            )

        PageVersionModel.objects.filter(
            page=page_model,
            status=PageStatus.PUBLISHED.value,
        ).update(
            status=PageStatus.ARCHIVED.value,
        )

        draft.published_at = timezone.now()
        draft.status = PageStatus.PUBLISHED.value
        draft.save(
            update_fields=["status", "published_at"],
        )

        page = page_model_to_domain(
            page_model=page_model,
            status=PageStatus.PUBLISHED,
        )

        if not page:
            raise PageRepositoryError(
                "Page failed to Publish."
            )

        # Save a draft version of the published page
        page.status = PageStatus.DRAFT
        self.save_version(page)

        # Return correct Page Status
        page.status = PageStatus.PUBLISHED

        return page