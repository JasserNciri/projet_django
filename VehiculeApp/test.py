from django.test import TestCase
from django.urls import reverse
from django.core.exceptions import ValidationError
from EntrepriseApp.models import Utilisateur, Entreprise
from .models import Vehicule


def creer_entreprise(type_entreprise="transporteur", n=1):
    gerant = Utilisateur.objects.create_user(username=f"g{n}", email=f"g{n}@gmail.com", password="x12345678")
    return Entreprise.objects.create(
        raison_sociale=f"Entreprise {n}", matricule_fiscale=f"123456{n}AAM000",
        type_entreprise=type_entreprise, adresse="12 rue de la Liberte, Tunis 1000", gerant=gerant)


class VehiculeModelTest(TestCase):
    def setUp(self):
        self.transporteur = creer_entreprise("transporteur", 1)

    def test_creation_valide(self):
        v = Vehicule.objects.create(immatriculation="123TU4567", type_vehicule="fourgon",
                                    capacite_kg=2000, proprietaire=self.transporteur)
        self.assertEqual(str(v), "123TU4567")
        self.assertTrue(v.disponibilite)

    def test_capacite_minimale(self):
        with self.assertRaises(ValidationError):
            Vehicule.objects.create(immatriculation="1TU1", capacite_kg=50, proprietaire=self.transporteur)

    def test_proprietaire_doit_etre_transporteur(self):
        chargeur = creer_entreprise("chargeur", 2)
        with self.assertRaises(ValidationError):
            Vehicule.objects.create(immatriculation="2TU2", capacite_kg=500, proprietaire=chargeur)


class VehiculeViewsTest(TestCase):
    def setUp(self):
        self.transporteur = creer_entreprise("transporteur", 1)
        self.vehicule = Vehicule.objects.create(immatriculation="123TU4567", capacite_kg=1000,
                                                proprietaire=self.transporteur)

    def test_liste(self):
        r = self.client.get(reverse("vehicule:vehicule_list"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "123TU4567")

    def test_detail(self):
        r = self.client.get(reverse("vehicule:vehicule_detail", args=[self.vehicule.pk]))
        self.assertEqual(r.status_code, 200)

    def test_create(self):
        r = self.client.post(reverse("vehicule:vehicule_create"), {
            "immatriculation": "999TU9999", "type_vehicule": "camionette",
            "capacite_kg": 1200, "disponibilite": "on", "proprietaire": self.transporteur.pk})
        self.assertRedirects(r, reverse("vehicule:vehicule_list"))
        self.assertTrue(Vehicule.objects.filter(immatriculation="999TU9999").exists())

    def test_update(self):
        r = self.client.post(reverse("vehicule:vehicule_update", args=[self.vehicule.pk]), {
            "immatriculation": "123TU4567", "type_vehicule": "fourgon",
            "capacite_kg": 3000, "proprietaire": self.transporteur.pk})
        self.assertRedirects(r, reverse("vehicule:vehicule_list"))
        self.vehicule.refresh_from_db()
        self.assertEqual(self.vehicule.capacite_kg, 3000)
        self.assertFalse(self.vehicule.disponibilite)

    def test_delete(self):
        r = self.client.post(reverse("vehicule:vehicule_delete", args=[self.vehicule.pk]))
        self.assertRedirects(r, reverse("vehicule:vehicule_list"))
        self.assertFalse(Vehicule.objects.exists())
