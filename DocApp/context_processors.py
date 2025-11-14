from django.conf import settings


def ai_config(request):
    """
    Expose a flag indicating whether the AI assistant API key is configured.

    The actual key is never injected into templates to keep it off the client.
    """
    return {
        'DOCAPP_AI_KEY_CONFIGURED': bool(settings.DOCAPP_AI_API_KEY),
    }

