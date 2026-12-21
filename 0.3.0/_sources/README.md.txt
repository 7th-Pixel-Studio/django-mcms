# django-mcms documentation

django-mcms is a component-based website CMS for Django, by 7th Pixel
Studio. This folder documents how to use it, what it promises, and how it
is built.

## Where to start

| You want to | Read |
| --- | --- |
| Build a site with MCMS | [Guides](Guides/README.md), starting with [Getting started](Guides/01-Getting-started.md) |
| Look up a setting, URL, command or extension point | [API reference](API/README.md) |
| Understand one part of MCMS | [Packages](#packages) |
| Understand why MCMS is built the way it is | [Architecture](#architecture) |
| Work on MCMS itself | `DEVELOPMENT.md` at the repository root |
| Know a word's exact meaning | [Glossary](Glossary.md) |

## Guides

Task-based: getting started, editing pages, themes, showing your data,
adding components, plugins, several sites, deploying.

## API reference

What a project may rely on: settings, URLs, extension points, commands,
the page template, and event and check codes. Anything not documented there
is internal and may change in any release.

## Packages

One page per sub-package of `mcms`, describing what it does and how:

| Layer | Pages |
| --- | --- |
| Foundation | [core](Packages/core.md) |
| Building blocks | [content](Packages/content.md), [data](Packages/data.md), [design](Packages/design.md), [sites](Packages/sites.md), [files](Packages/files.md) |
| Presentation | [components](Packages/components.md), [render](Packages/render.md) |
| Features | [templates](Packages/templates.md), [layouts](Packages/layouts.md), [pages](Packages/pages.md), [plugins](Packages/plugins.md) |
| Runtime and tools | [runtime](Packages/runtime.md), [editor](Packages/editor.md), [seeds](Packages/seeds.md) |

The layers are explained in
[Package Architecture](Architecture/04-Package-Architecture.md).

## Architecture

- [Vision](Architecture/01-Vision.md) and
  [Principles](Architecture/02-Principles.md): what MCMS is for and the
  rules it is built by.
- [Repository Structure](Architecture/03-Repository-Structure.md) and
  [Package Architecture](Architecture/04-Package-Architecture.md): how the
  code is organised.
- [Architecture Decision Records](Architecture/Architecture-Decision-Records/README.md):
  each significant decision, with its context, alternatives and
  consequences.

## Which document wins

- An **accepted ADR** is the authority for the decision it records. A
  superseded ADR is kept for history; its status names the record that
  replaced it.
- The **API reference** is the authority for what projects may rely on.
- **Guides, package pages and overview documents** explain; when they
  disagree with an ADR or the code, that is a documentation bug to fix.

## Keeping the documentation current

A change that adds or changes behaviour updates, in the same pull request:

- the package page of what changed;
- the API reference, if a setting, URL, command or extension point changed;
- a guide, if a task is done differently;
- an ADR (new, amended or superseded), if an architectural decision changed;
- `CHANGELOG.md`.

Outdated documentation is a defect.
