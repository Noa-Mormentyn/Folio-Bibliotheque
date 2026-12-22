from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from catalogue.models import Auteur, Livre
from tableau_bord.models import Emprunt


class SyncDisponibilite(TestCase):
    def setUp(self):
        a = Auteur.objects.create(nom="Hugo", prenom="Victor")
        self.livre = Livre.objects.create(titre="Les Misérables", auteur=a, annee=1862)
        self.user = User.objects.create_user("alice", "a@m.fr", "pw-12345!")

    def test_creation_rend_indisponible(self):
        Emprunt.objects.create(livre=self.livre, utilisateur=self.user)
        self.livre.refresh_from_db()
        self.assertFalse(self.livre.disponible)

    def test_retour_rend_disponible(self):
        e = Emprunt.objects.create(livre=self.livre, utilisateur=self.user)
        e.date_retour = timezone.now()
        e.save()
        self.livre.refresh_from_db()
        self.assertTrue(self.livre.disponible)

    def test_suppression_rend_disponible(self):
        e = Emprunt.objects.create(livre=self.livre, utilisateur=self.user)
        e.delete()
        self.livre.refresh_from_db()
        self.assertTrue(self.livre.disponible)


class DashboardAcces(TestCase):
    def test_anonyme_redirige(self):
        self.assertEqual(self.client.get("/dashboard/").status_code, 302)

    def test_membre_simple_redirige(self):
        User.objects.create_user("bob", "b@m.fr", "pw-12345!")
        self.client.login(username="bob", password="pw-12345!")
        self.assertEqual(self.client.get("/dashboard/").status_code, 302)

    def test_superuser_acces(self):
        User.objects.create_superuser("root", "r@m.fr", "pw-12345!")
        self.client.login(username="root", password="pw-12345!")
        self.assertEqual(self.client.get("/dashboard/").status_code, 200)
        self.assertEqual(self.client.get("/dashboard/statistiques/emprunts/").status_code, 200)

    def test_section_inconnue_404(self):
        User.objects.create_superuser("root", "r@m.fr", "pw-12345!")
        self.client.login(username="root", password="pw-12345!")
        self.assertEqual(self.client.get("/dashboard/statistiques/toto/").status_code, 404)

    def test_creation_emprunt_anonyme_refusee(self):
        a = Auteur.objects.create(nom="Hugo", prenom="Victor")
        livre = Livre.objects.create(titre="X", auteur=a, annee=1862)
        u = User.objects.create_user("c", "c@m.fr", "pw-12345!")
        r = self.client.post("/dashboard/ajouter-emprunt/", {"livre": livre.pk, "utilisateur": u.pk})
        self.assertNotEqual(r.status_code, 200)
        self.assertEqual(Emprunt.objects.count(), 0)