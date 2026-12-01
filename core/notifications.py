import logging
import threading

from django.conf import settings
from django.core.mail import EmailMessage

logger = logging.getLogger(__name__)


def _envoyer(email):
    try:
        email.send()
    except Exception:
        logger.exception("Echec de l'envoi de l'alerte e-mail de contact")


def notify_new_message(message, recipient):
    """Prévient par e-mail à chaque nouveau message de contact.

    N'échoue jamais et ne fait jamais attendre le visiteur : l'envoi part dans
    un thread d'arrière-plan (désactivable avec NOTIFY_ASYNC=False, notamment pour les tests).
    """
    if not recipient:
        return
    nom = " ".join(message.name.split())  # supprime tout retour à la ligne
    email = EmailMessage(
        subject=f"Portfolio : nouveau message de {nom}",
        body=f"De : {nom} <{message.email}>\n\n{message.message}",
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[recipient],
        reply_to=[message.email],
    )
    if getattr(settings, "NOTIFY_ASYNC", True):
        threading.Thread(target=_envoyer, args=(email,), daemon=True).start()
    else:
        _envoyer(email)
