from django.test import TestCase
from django.urls import reverse
from django.core.exceptions import ValidationError
from .models import Utilisateur, Entreprise


def creer_utilisateur(username="gerant1", email="gerant1@gmail.com"):
    return Utilisateur.objects.create_user(username=username, email=email, password="motdepasse123")


class UtilisateurModelTest(TestCase):
    def test_generation_user_id(self):
        u = creer_utilisateur()
        self.assertTrue(u.user_id.endswith("user00"))

    def test_email_doit_etre_gmail(self):
        u = Utilisateur(username="x", email="x@yahoo.fr", password="x")
        with self.assertRaises(ValidationError):
            u.full_clean()


class EntrepriseModelTest(TestCase):
    def setUp(self):
        self.gerant = creer_utilisateur()

    def test_creation_entreprise_valide(self):
        e = Entreprise.objects.create(
            raison_sociale="Societe Test", matricule_fiscale="1234567AAM000",
            type_entreprise="chargeur", adresse="12 rue de la Liberte, Tunis 1000",
            gerant=self.gerant)
        self.assertEqual(str(e), "Societe Test")

    def test_matricule_invalide(self):
        with self.assertRaises(ValidationError):
            Entreprise.objects.create(
                raison_sociale="Societe Test", matricule_fiscale="ABC",
                adresse="12 rue de la Liberte, Tunis 1000", gerant=self.gerant)

    def test_adresse_trop_courte(self):
        with self.assertRaises(ValidationError):
            Entreprise.objects.create(
                raison_sociale="Societe Test", matricule_fiscale="1234567AAM000",
                adresse="court", gerant=self.gerant)


class EntrepriseViewsTest(TestCase):
    def setUp(self):
        self.gerant = creer_utilisateur()
        self.entreprise = Entreprise.objects.create(
            raison_sociale="Societe Test", matricule_fiscale="1234567AAM000",
            adresse="12 rue de la Liberte, Tunis 1000", gerant=self.gerant)

    def test_liste(self):
        r = self.client.get(reverse("entreprise:entreprise_list"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Societe Test")

    def test_detail(self):
        r = self.client.get(reverse("entreprise:entreprise_detail", args=[self.entreprise.pk]))
        self.assertEqual(r.status_code, 200)

    def test_create(self):
        g2 = creer_utilisateur("gerant2", "gerant2@gmail.com")
        r = self.client.post(reverse("entreprise:entreprise_create"), {
            "raison_sociale": "Nouvelle", "matricule_fiscale": "7654321BBM111",
            "type_entreprise": "transporteur", "adresse": "45 avenue Habib Bourguiba, Sfax",
            "gerant": g2.pk})
        self.assertRedirects(r, reverse("entreprise:entreprise_list"))
        self.assertTrue(Entreprise.objects.filter(raison_sociale="Nouvelle").exists())

    def test_update(self):
        r = self.client.post(reverse("entreprise:entreprise_update", args=[self.entreprise.pk]), {
            "raison_sociale": "Modifiee", "matricule_fiscale": "1234567AAM000",
            "type_entreprise": "chargeur", "adresse": "12 rue de la Liberte, Tunis 1000",
            "gerant": self.gerant.pk})
        self.assertRedirects(r, reverse("entreprise:entreprise_list"))
        self.entreprise.refresh_from_db()
        self.assertEqual(self.entreprise.raison_sociale, "Modifiee")

    def test_delete(self):
        r = self.client.post(reverse("entreprise:entreprise_delete", args=[self.entreprise.pk]))
        self.assertRedirects(r, reverse("entreprise:entreprise_list"))
        self.assertFalse(Entreprise.objects.exists())
