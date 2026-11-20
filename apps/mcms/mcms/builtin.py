from .runtime import MCMSRuntime

from .models import Destination


def register_models(application: MCMSRuntime):
    application.data_registry.register("destinations", Destination)
