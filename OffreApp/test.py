from datetime import date, timedelta
from django.test import TestCase
from django.urls import reverse
from django.core.exceptions import ValidationError
from EntrepriseApp.models import Utilisateur, Entreprise
from ExpeditionApp.models import Expedition
from VehiculeApp.models import Vehicule
from .models import Offre


def creer_entreprise(type_entreprise, n):
    gerant = Utilisateur.objects.create_user(username=f"g{n}", email=f"g{n}@gmail.com", password="x12345678")
    return Entreprise.objects.create(
        raison_sociale=f"Entreprise {n}", matricule_fiscale=f"123456{n}AAM000",
        type_entreprise=type_entreprise, adresse="12 rue de la Liberte, Tunis 1000", gerant=gerant)


class OffreBaseTest(TestCase):
    def setUp(self):
        self.chargeur = creer_entreprise("chargeur", 1)
        self.transporteur = creer_entreprise("transporteur", 2)
        self.transporteur2 = creer_entreprise("transporteur", 3)
        self.expedition = Expedition.objects.create(
            ville_depart="Tunis", ville_arrivee="Sfax", poids_kg=1000,
            date_souhaitee=date.today() + timedelta(days=7), description="Palettes", entreprise=self.chargeur)
        self.vehicule = Vehicule.objects.create(immatriculation="100TU1000", type_vehicule="fourgon",
                                                capacite_kg=3000, proprietaire=self.transporteur)
        self.vehicule2 = Vehicule.objects.create(immatriculation="200TU2000", type_vehicule="camionette",
                                                 capacite_kg=1500, proprietaire=self.transporteur2)

    def creer_offre(self, **kwargs):
        data = dict(prix=500, delai_jours=3, expedition=self.expedition,
                    transporteur=self.transporteur, vehicule=self.vehicule)
        data.update(kwargs)
        return Offre.objects.create(**data)


class OffreModelTest(OffreBaseTest):
    def test_creation_valide(self):
        o = self.creer_offre()
        self.assertEqual(o.statut, "proposee")

    def test_prix_positif(self):
        with self.assertRaises(ValidationError):
            self.creer_offre(prix=0)

    def test_transporteur_obligatoire(self):
        with self.assertRaises(ValidationError):
            self.creer_offre(transporteur=self.chargeur)

    def test_vehicule_doit_appartenir_au_transporteur(self):
        with self.assertRaises(ValidationError):
            self.creer_offre(vehicule=self.vehicule2)

    def test_une_seule_offre_proposee_par_transporteur(self):
        self.creer_offre()
        with self.assertRaises(ValidationError):
            self.creer_offre()

    def test_vehicule_indisponible(self):
        self.vehicule.disponibilite = False
        self.vehicule.save()
        with self.assertRaises(ValidationError):
            self.creer_offre()

    def test_poids_incompatible(self):
        self.expedition.poids_kg = 20000
        self.expedition.save()
        with self.assertRaises(ValidationError):
            self.creer_offre()

    def test_acceptation_attribue_expedition_et_refuse_autres(self):
        o1 = self.creer_offre()
        o2 = self.creer_offre(transporteur=self.transporteur2, vehicule=self.vehicule2)
        o1.statut = "acceptee"
        o1.save()
        o2.refresh_from_db()
        self.expedition.refresh_from_db()
        self.assertEqual(self.expedition.statut, "attribuee")
        self.assertEqual(o2.statut, "refusee")

    def test_expedition_non_publiee_refuse_offre(self):
        self.expedition.statut = "annulee"
        self.expedition.save()
        with self.assertRaises(ValidationError):
            self.creer_offre()


class OffreViewsTest(OffreBaseTest):
    def setUp(self):
        super().setUp()
        self.offre = self.creer_offre()

    def test_liste(self):
        r = self.client.get(reverse("offre:offre_list"))
        self.assertEqual(r.status_code, 200)

    def test_detail(self):
        r = self.client.get(reverse("offre:offre_detail", args=[self.offre.pk]))
        self.assertEqual(r.status_code, 200)

    def test_create(self):
        r = self.client.post(reverse("offre:offre_create"), {
            "prix": "800", "delai_jours": 2, "statut": "proposee",
            "expedition": self.expedition.pk, "transporteur": self.transporteur2.pk,
            "vehicule": self.vehicule2.pk})
        self.assertRedirects(r, reverse("offre:offre_list"))
        self.assertEqual(Offre.objects.count(), 2)

    def test_update(self):
        r = self.client.post(reverse("offre:offre_update", args=[self.offre.pk]), {
            "prix": "650", "delai_jours": 4, "statut": "proposee",
            "expedition": self.expedition.pk, "transporteur": self.transporteur.pk,
            "vehicule": self.vehicule.pk})
        self.assertRedirects(r, reverse("offre:offre_list"))
        self.offre.refresh_from_db()
        self.assertEqual(self.offre.prix, 650)

    def test_delete(self):
        r = self.client.post(reverse("offre:offre_delete", args=[self.offre.pk]))
        self.assertRedirects(r, reverse("offre:offre_list"))
        self.assertFalse(Offre.objects.exists())
