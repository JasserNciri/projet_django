# TransConnect

## API REST

API ouverte (sans authentification, voir workshop de sécurisation). Préfixe `/api/`, page racine navigable : `/api/`.

| Ressource  | URL                          | Verbes autorisés                       |
|------------|------------------------------|----------------------------------------|
| Expedition | `/api/expeditions/`          | GET, POST                              |
| Expedition | `/api/expeditions/{id}/`     | GET, PUT, PATCH, DELETE                |
| Offres d'une expédition | `/api/expeditions/{id}/offres/` | GET (triées par prix croissant) |
| Vehicule   | `/api/vehicules/` et `/{id}/` | GET, POST / GET, PUT, PATCH, DELETE   |
| Offre      | `/api/offres/` et `/{id}/`   | GET, POST / GET, PUT, PATCH, DELETE    |
| Entreprise | `/api/entreprises/` et `/{id}/` | GET uniquement (lecture seule)      |

Pagination : 5 par page (`?page=2`). Filtres : `?statut=`, `?ville_depart=`, `?search=`, `?ordering=`, etc.
Bonus : `?date_souhaitee_after=AAAA-MM-JJ&date_souhaitee_before=AAAA-MM-JJ` sur les expéditions.

Les règles métier du modèle (`clean()`) sont réutilisées par les serializers via `config/serializer_mixins.py` (`ModelCleanMixin`) : une violation donne un 400 lisible, jamais un 500.

## Workshop DRF — Partie A (inventaire des règles)

| Règle | Où elle vit | Rôle de l'API |
|-------|-------------|---------------|
| Poids > 0 (Expedition) | `validators` du modèle (`MinValueValidator(0.01)`) | repris automatiquement par DRF |
| Entreprise de type chargeur | `clean()` du modèle | réutilisée via `ModelCleanMixin` |
| Villes différentes | serializer (`validate`) | règle de saisie propre à l'API |
| Date souhaitée non passée | serializer (`validate_date_souhaitee`) | règle de saisie propre à l'API |

## Partie B — Observation filtre exact vs recherche

`?ville_depart=sfax` (minuscules) renvoie **0 résultat** alors que `?ville_depart=Sfax` en renvoie, et `?search=sfax` renvoie les mêmes résultats que `Sfax`.
`filterset_fields` fait une égalité exacte (sensible à la casse sur SQLite) ; `search_fields` fait une recherche partielle (`icontains`), insensible à la casse, sur plusieurs champs à la fois.

## Partie B — Inventaire des règles d'Offre

| Règle | Où vit-elle ? | Action côté API |
|-------|---------------|-----------------|
| prix > 0 ; délai ≥ 1 | `validators` du modèle | rien (repris par DRF) |
| 1. Seul un transporteur crée une offre | `clean()` | mixin |
| 2. Véhicule de l'entreprise du transporteur | `clean()` | mixin |
| 3. Expédition au statut `publiee` | `clean()` | mixin |
| 4. Pas deux offres `proposee` (même entreprise/expédition) | `clean()` | mixin |
| 6. Véhicule indisponible refusé | `clean()` | mixin |
| 7. Type de véhicule compatible avec le poids | `clean()` (`POIDS_PAR_TYPE`) | mixin |
| 5. Cascade à l'acceptation | `save()` du modèle | rien à écrire |

`prix` : `max_digits=10, decimal_places=2` (2 décimales, modèle non modifié ; le TND en comporte 3 en pratique, à ajuster si l'enseignant l'exige).
`related_name` de `Offre.expedition` = `offres` (donc `expedition.offres`, pas `offre_set`).

## Partie B — Entreprise en lecture seule

Les comptes (gérant, mots de passe) sont traités au workshop de sécurisation : créer/modifier une entreprise via l'API impliquerait de gérer le compte `gerant`. Le champ `gerant` est exclu du serializer. Les règles `matricule_fiscale` et `adresse` (≥ 20 car.) ne sont donc pas exercées par l'API ; vérifiables dans le shell avec `full_clean()` (matricule `1234567ABM000` valide, `123` invalide).

## Partie B — Tableau de tests (observé)

| # | Requête | Attendu | Observé |
|---|---------|---------|---------|
| 1 | GET `/api/entreprises/?type_entreprise=transporteur` | 200, transporteurs seulement | 200 |
| 2 | POST `/api/entreprises/` | 405 | 405 |
| 3 | POST `/api/vehicules/` capacite_kg = 0 | 400 | 400 |
| 4 | POST `/api/vehicules/` entreprise chargeur | 400 | 400 |
| 5 | POST `/api/offres/` prix = 0 ou delai_jours = 0 | 400 | 400 |
| 6 | POST `/api/offres/` par un chargeur | 400 | 400 |
| 7 | POST `/api/offres/` expédition non publiée | 400 | non rejoué manuellement (règle 3 dans `clean()`, appliquée par le mixin) |
| 8 | Véhicule d'une autre entreprise / indisponible | 400 | 400 / 400 |
| 9 | Camionnette sur 5 000 kg | 400 | 400 |
| 10 | POST `/api/offres/` valide | 201, `proposee` | 201, `proposee` |
| 11 | Deux POST identiques | 201 puis 400 | 201 puis 400 |
| 12 | GET `/api/expeditions/{id}/offres/` | 200, prix croissant | 200 |

Remarque : le champ `capacite_kg` a un minimum de 100 dans le modèle (pas seulement non nul).
