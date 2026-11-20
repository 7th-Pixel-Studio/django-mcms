# MCMS [Package Name]

**MCMS [Package Name]** is a component of the Modular Content Management System (MCMS), responsible for [briefly describe the primary responsibility of this package].

## Overview

[Provide a brief explanation of the package, the problem it solves, and its role within the MCMS architecture.]

## Features

- [Key feature or capability 1]
- [Key feature or capability 2]
- [Key feature or capability 3]
- [Additional capabilities]

## Architecture and Responsibilities

Describe the main responsibilities of this package and the boundaries of what it handles.

### Core Components

| Component | Description |
|---|---|
| `ComponentName` | Brief description of its responsibility. |
| `AnotherComponent` | Brief description of its responsibility. |

### Integration

Explain how this package interacts with other MCMS packages and the main MCMS application.

## Global Application References

The MCMS application exposes shared objects and services through its application configuration in the `apps` module.

These references allow packages to access application-level functionality without unnecessarily creating duplicate instances.

| Reference | Description |
|---|---|
| `apps.reference_name` | Description of the globally accessible object or service. |
| `apps.another_reference` | Description of the globally accessible object or service. |

**Note:** Include only references relevant to this package. Document the expected import path and initialization requirements where applicable.

## Dependencies

### Internal Dependencies

The following MCMS packages are required by this package:

| Package | Purpose |
|---|---|
| `mcms-core` | Description of why this package is required. |
| `mcms-another` | Description of why this package is required. |

### External Dependencies

The following third-party packages are required:

| Package | Purpose |
|---|---|
| `dependency-name` | Description of its purpose. |

## Installation

Install the package using `uv`:

```bash
uv add mcms-[package-name]
```

For local development within the MCMS workspace, refer to the root workspace configuration.

## Usage

Provide a basic example demonstrating how to use the package.

```python
# Import the relevant components.
from mcms_package import SomeComponent

# Demonstrate basic usage.
```

## Configuration

Document any settings, environment variables, or configuration options required by this package.

| Setting | Description | Default |
|---|---|---|
| `MCMS_SETTING_NAME` | Description of the setting. | `None` |

## Development

### Running Tests

```bash
pytest
```

### Code Quality

```bash
ruff check .
ruff format .
mypy .
```

## Related Packages

- [`mcms-core`](../mcms_core/README.md) — Description.
- [`mcms-another`](../mcms_another/README.md) — Description.

## License

[Specify the applicable license.]