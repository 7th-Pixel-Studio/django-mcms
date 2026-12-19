"""Value types used by MCMS components."""

# Component values are intentionally broad at this stage.
#
# The component system must be capable of carrying normal Python values
# without imposing a second content/value abstraction over mcms.content.
#
# Dynamic values and bindings will be introduced later by mcms.data.
type ComponentValue = object
