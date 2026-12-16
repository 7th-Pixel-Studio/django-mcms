from .models import Destination
from .runtime import MCMSRuntime


def register_models(application: MCMSRuntime):
    application.data_registry.register("destinations", Destination)
