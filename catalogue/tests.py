from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase, override_settings

from catalogue.models import LienConnexion, SecuriteUtilisateur


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class DoubleAuthentification(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("alice", "alice@m.fr", "pw-12345!")
        SecuriteUtilisateur.objects.create(user=self.user, a2f_active=True)

    def test_connexion_envoie_un_lien(self):
        self.client.post("/login/", {"username": "alice", "password": "pw-12345!"})
        self.assertEqual(LienConnexion.objects.filter(user=self.user).count(), 1)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("/valider/", mail.outbox[0].body)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_delai_entre_deux_envois(self):
        self.client.post("/login/", {"username": "alice", "password": "pw-12345!"})
        self.client.post("/login/", {"username": "alice", "password": "pw-12345!"})
        self.assertEqual(len(mail.outbox), 1)

    def test_sans_a2f_connexion_directe(self):
        User.objects.create_user("bob", "bob@m.fr", "pw-12345!")
        self.client.post("/login/", {"username": "bob", "password": "pw-12345!"})
        self.assertIn("_auth_user_id", self.client.session)
        self.assertEqual(len(mail.outbox), 0)