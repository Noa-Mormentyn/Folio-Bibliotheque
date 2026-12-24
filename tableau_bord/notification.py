import logging

from django.core.mail import send_mail

from catalogue.models import Reservation
from catalogue.models import Preferences

logger = logging.getLogger(__name__)


def notifier_premier_reservataire(livre):
    """Prévient la personne qui attend le livre depuis le plus longtemps."""
    premiere = (
        Reservation.objects.filter(livre=livre)
        .select_related("user")
        .order_by("created_at")
        .first()
    )
    if premiere is None or not premiere.user.email:
        return
    if not Preferences.pour(premiere.user).notifications_email:
        return
    try:
        send_mail(
            subject=f"Le livre « {livre.titre} » est disponible",
            message=(
                f"Bonjour {premiere.user.username},\n\n"
                f"Le livre « {livre.titre} » que vous avez réservé est disponible. "
                "Vous pouvez venir le récupérer à la bibliothèque.\n\n"
                "L'équipe Folio"
            ),
            from_email=None,
            recipient_list=[premiere.user.email],
            fail_silently=False,
        )
    except Exception:
        # Le retour du livre est déjà enregistré : un échec d'envoi ne doit pas le défaire
        logger.exception("Échec de l'envoi de la notification pour le livre %s", livre.pk)