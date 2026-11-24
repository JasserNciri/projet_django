from datetime import date, timedelta
from django.test import TestCase
from django.urls import reverse
from django.core.exceptions import ValidationError
from EntrepriseApp.models import Utilisateur, Entreprise
from .models import Expedition


def creer_entreprise(type_entreprise="chargeur", n=1):
    gerant = Utilisateur.objects.create_user(username=f"g{n}", email=f"g{n}@gmail.com", password="x12345678")
    return Entreprise.objects.create(
        raison_sociale=f"Entreprise {n}", matricule_fiscale=f"123456{n}AAM000",
        type_entreprise=type_entreprise, adresse="12 rue de la Liberte, Tunis 1000", gerant=gerant)


def creer_expedition(entreprise, poids=1000):
    return Expedition.objects.create(
        ville_depart="Tunis", ville_arrivee="Sfax", poids_kg=poids,
        date_souhaitee=date.today() + timedelta(days=7), description="Palettes", entreprise=entreprise)


class ExpeditionModelTest(TestCase):
    def setUp(self):
        self.chargeur = creer_entreprise("chargeur", 1)

    def test_reference_generee(self):
        e1 = creer_expedition(self.chargeur)
        e2 = creer_expedition(self.chargeur)
        self.assertRegex(e1.reference, r"^EXP-\d{2}-00001$")
        self.assertTrue(e2.reference.endswith("00002"))
        self.assertEqual(e1.statut, "publiee")

    def test_poids_nul_refuse(self):
        with self.assertRaises(ValidationError):
            creer_expedition(self.chargeur, poids=0)

    def test_entreprise_doit_etre_chargeur(self):
        transporteur = creer_entreprise("transporteur", 2)
        with self.assertRaises(ValidationError):
            creer_expedition(transporteur)


class ExpeditionViewsTest(TestCase):
    def setUp(self):
        self.chargeur = creer_entreprise("chargeur", 1)
        self.expedition = creer_expedition(self.chargeur)

    def test_liste(self):
        r = self.client.get(reverse("expedition:expedition_list"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, self.expedition.reference)

    def test_detail(self):
        r = self.client.get(reverse("expedition:detail", args=[self.expedition.reference]))
        self.assertEqual(r.status_code, 200)

    def test_create(self):
        r = self.client.post(reverse("expedition:expedition_create"), {
            "ville_depart": "Sousse", "ville_arrivee": "Gabes", "poids_kg": "500",
            "date_souhaitee": (date.today() + timedelta(days=3)).isoformat(),
            "description": "Cartons", "entreprise": self.chargeur.pk})
        self.assertRedirects(r, reverse("expedition:list"))
        self.assertTrue(Expedition.objects.filter(ville_depart="Sousse").exists())

    def test_update(self):
        r = self.client.post(reverse("expedition:expedition_update", args=[self.expedition.pk]), {
            "ville_depart": "Bizerte", "ville_arrivee": "Sfax", "poids_kg": "1000",
            "date_souhaitee": self.expedition.date_souhaitee.isoformat(),
            "description": "Palettes", "entreprise": self.chargeur.pk})
        self.assertRedirects(r, reverse("expedition:list"))
        self.expedition.refresh_from_db()
        self.assertEqual(self.expedition.ville_depart, "Bizerte")

    def test_delete(self):
        r = self.client.post(reverse("expedition:delete", args=[self.expedition.reference]))
        self.assertRedirects(r, reverse("expedition:list"))
        self.assertFalse(Expedition.objects.exists())
