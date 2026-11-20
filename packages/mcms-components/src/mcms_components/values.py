"""Value types used by MCMS components."""

from typing import TypeAlias


# Component values are intentionally broad at this stage.
#
# The component system must be capable of carrying normal Python values
# without imposing a second content/value abstraction over mcms_content.
#
# Dynamic values and bindings will be introduced later by mcms_data.
ComponentValue: TypeAlias = object
