# Flow.io pour Home Assistant

Intégration personnalisée pour le contrôleur de piscine Flow.io (firmware [Flow.io-Waveshare](https://github.com/christophebelmont/Flow.io-Waveshare)). Elle ne remplace pas la découverte MQTT du firmware : elle lit les entités qu'il publie et ajoute par-dessus de la qualité d'eau, des alertes, des volumes injectés, de l'autonomie de cuve, des notifications et des outils de diagnostic.

Elle ne pilote jamais le dosage. Les services ne font que déclencher des commandes que le firmware expose déjà sous forme d'entités.

## Ce que l'intégration ajoute

- Des cartes Lovelace `custom:flowio-*` (piscine, sondes, filtration, traitement, équipements, alarmes, historique…), embarquées dans la release et servies automatiquement. Catalogue et exemples YAML : [cards/README.md](cards/README.md) ; index de la documentation : [docs/CARTES.md](docs/CARTES.md).
- Des capteurs : qualité du pH, de l'ORP et de l'eau, volumes injectés du jour, autonomie des cuves, redémarrages du contrôleur.
- Des alertes (`binary_sensor`) avec notifications, boutons d'action et seuils réglables (`number`).
- Des notifications de marche et d'arrêt des équipements que tu choisis, adaptées à Android et à iPhone, avec un suivi en direct facultatif de la filtration.
- Des réparations Home Assistant et un export de diagnostic.
- Quatre services : forçage temporaire, fin de forçage, cuve remplie, remise à zéro d'un compteur de marche.

## Installation (HACS)

1. Dans HACS, ajoute ce dépôt comme dépôt personnalisé, catégorie **Intégration**.
2. Installe **Flow.io**, puis redémarre Home Assistant.
3. Va dans Paramètres → Appareils et services → Ajouter une intégration → **Flow.io**.

Prérequis : l'intégration MQTT de Home Assistant, et le contrôleur Flow.io qui publie ses entités par découverte MQTT. Pour les notifications : l'application mobile Home Assistant sur au moins un téléphone.

Mise à jour : HACS propose chaque version publiée (voir le [CHANGELOG](CHANGELOG.md)). Après une mise à jour, redémarre Home Assistant.

Les cartes sont incluses dans l'intégration : il ne faut pas les ajouter en plus comme dépôt HACS ou comme ressource Dashboard, sinon elles seraient chargées deux fois.

L'icône et le logo Flow.io viennent du dossier `custom_components/flowio/brand/`, pris en compte par Home Assistant 2026.3 ou plus récent.

Sur la fiche de l'appareil Flow.io, le lien de configuration ouvre la fiche de l'appareil MQTT du contrôleur et ses entités, sans les dupliquer. Le lien apparaît lorsqu'au moins une entité MQTT de référence est enregistrée et que les entités trouvées désignent un seul appareil ; il est retiré si l'appareil disparaît ou si plusieurs appareils correspondent.

## Configuration

Les réglages se font à l'ajout, puis dans Appareils et services → Flow.io → **Configurer**.

| Réglage | Rôle | Défaut |
|---|---|---|
| Préfixe des entités | Doit correspondre au préfixe d'entité Home Assistant réglé dans le firmware | `fio` |
| Téléphones à notifier | Appareils de l'application mobile Home Assistant, plusieurs possibles. Aucun coché : aucune notification | aucun |
| Racine MQTT du contrôleur | Facultative, de la forme `flowio/ESP32-XXXXXX`. Renseignée, l'intégration lit le volume réellement injecté, mesuré par le firmware. Vide, elle utilise l'estimation | vide |
| Slot de la pompe pH | Sert aux cuves, au topic des volumes et aux compteurs de marche | 1 |
| Slot de la pompe désinfectant | Idem | 2 |
| Notifier les niveaux « à surveiller » | Active les alertes de niveau moyen | non |

Options de notification, dans **Configurer** seulement :

| Réglage | Rôle | Défaut |
|---|---|---|
| Équipements à notifier | Cases à cocher. Rien de coché : aucune notification de marche ou d'arrêt | aucun |
| Notifier quand un équipement démarre | Active les notifications de démarrage | oui |
| Notifier quand un équipement s'arrête | Active les notifications d'arrêt | oui |
| Ajouter le récapitulatif | pH, ORP, températures, pression et cuves sous chaque notification | oui |
| Suivre la filtration en direct | Carte en direct sur l'écran verrouillé (voir plus bas) | non |
| Niveau d'interruption iPhone des alertes | Discret, normal ou urgent | urgent |

Le préfixe est mis en minuscules, sans espace ni `_` final. Il ne peut contenir que des lettres minuscules, des chiffres et des `_`, et ne peut pas être vide. Un même préfixe ne peut être ajouté qu'une fois.

Par défaut, le firmware utilise le préfixe `fio`, la base MQTT `flowio` et un identifiant dérivé de l'appareil (de la forme `ESP32-XXXXXX`). La racine complète ressemble donc à `flowio/ESP32-XXXXXX`.

## Entités lues

| Usage | Entité |
|---|---|
| pH, ORP, température de l'eau | `sensor.<préfixe>_io_ph`, `io_orp`, `io_wat_tmp` |
| Température de l'air, pression (récapitulatif des notifications) | `sensor.<préfixe>_io_air_tmp`, `io_psi` |
| Filtration | `switch.<préfixe>_io_flt_pmp` |
| Plage de filtration prévue (en heures ; attribut `scheduled_minutes`) | `sensor.<préfixe>_pl_flt_start`, `pl_flt_stop` |
| Débits des pompes (L/h) | `number.<préfixe>_pd1_flow` (pH), `pd2_flow` (désinfectant) |
| Marche du jour des pompes | `sensor.<préfixe>_pd_ph_pmp_upt` / `pd_chl_pmp_upt`, sinon `data_(144+slot)` |
| Cuves | `sensor.<préfixe>_data_(112+2×slot)` (litres) et `data_(113+2×slot)` (pourcentage) |
| Temps de fonctionnement du contrôleur (minutes) | `sensor.<préfixe>_sys_upt_mn` |
| Volume injecté mesuré (facultatif) | topic MQTT `<racine>/rt/pdm/metrics/pd<slot>`, champ `injected.day_ml` |

Les valeurs `data_*` (cuves, compteurs) ne sont publiées dans Home Assistant que si elles sont activées dans le firmware. Les unités de temps `s`, `min`, `mn` et `h` sont reconnues. La température de l'air, la pression, les cuves et la plage de filtration ne servent qu'aux notifications : si elles sont absentes, elles n'y figurent pas.

## Qualité de l'eau

Plages par défaut, bornes incluses, réglables dans les entités `number` de l'appareil :

| Mesure | Bon | Moyen | Mauvais |
|---|---|---|---|
| pH | 7,0 à 7,4 | 6,8 à 7,6 | hors plage moyenne |
| ORP (mV) | 650 à 750 | 600 à 800 | hors plage moyenne |

Les valeurs du pH et la cible ORP viennent de [`cards/docs/CHEMISTRY.md`](cards/docs/CHEMISTRY.md). Les bornes « moyen » de l'ORP sont un choix par défaut à adapter à ton installation.

Capteurs : `Qualité pH`, `Qualité ORP` et `Qualité de l'eau` (le pire des deux). Ils sont évalués en permanence.

> **Mesures peu fiables pompe arrêtée.** Quand la filtration est arrêtée, l'eau stagne autour des sondes : le pH et l'ORP peuvent être erronés. Les capteurs de qualité portent alors un attribut `warning`, et le capteur « Mesures pH/ORP peu fiables (filtration arrêtée) » est activé. Les notifications ajoutent aussi une ligne d'avertissement dans le récapitulatif.

### Tendance du pH et de l'ORP

Les capteurs `Tendance pH (24 h)` (en pH/24 h) et `Tendance ORP (24 h)` (en mV/24 h) donnent la dérive de la mesure : pente des moyennes horaires sur les dernières 24 h, exprimée par 24 h. Une valeur positive indique une hausse. Seules les mesures prises filtration en marche sont retenues, et les moyennes horaires sont gardées 7 jours, y compris après un redémarrage de Home Assistant.

Attributs : `slope_7d_per_day` (dérive par jour sur 7 jours, après au moins 24 h de données), `std_24h` (écart-type, mesure de stabilité), `hours_with_data_24h` et `hours_with_data_7d`. L'état est inconnu tant que les données couvrent moins de 6 h (4 heures de mesures au minimum). Un pH qui dérive régulièrement, ou une sonde qui devient lente, se voit ici avant l'alerte de qualité.

## Volumes injectés et autonomie

Les capteurs `pH injecté` et `Désinfectant injecté` donnent le volume du jour en mL. Leur attribut `value_source` indique l'origine :

- `firmware` : volume réellement injecté, lu sur `<racine>/rt/pdm/metrics/pd<slot>` quand la racine MQTT est renseignée. Il n'est retenu que s'il a été reçu le jour courant.
- `estimation` : repli quand la racine est vide, que le topic n'est pas publié, que le message est invalide ou que la valeur date d'hier. Estimation = temps de marche (s) / 3600 × débit configuré (L/h) × 1000.

Les attributs `firmware_day_ml` et `estimated_ml` permettent de comparer les deux. Avec l'estimation, changer le débit réestime tout le compteur du jour.

L'autonomie d'une cuve est le volume restant divisé par la moyenne des totaux journaliers des 7 derniers jours. Elle apparaît après au moins un jour complet observé.

## Alertes

Chaque alerte est un `binary_sensor` de classe problème. Les seuils sont des entités `number` réglables.

| Alerte | Condition par défaut | Délai avant alerte | Filtration requise |
|---|---|---|---|
| pH mauvais | hors plage moyenne | 30 min | oui |
| pH à surveiller | hors plage bonne | 60 min | oui |
| ORP mauvais | hors plage moyenne | 60 min | oui |
| ORP à surveiller | hors plage bonne | 120 min | oui |
| Risque de gel | eau sous 4 °C | immédiat | non |
| Eau trop chaude | eau au-dessus de 32 °C | 60 min | non |
| Cuve pH basse | niveau sous 15 % | immédiat | non |
| Cuve désinfectant basse | niveau sous 15 % | immédiat | non |
| Contrôleur hors ligne | données indisponibles | 10 min (réglable) | non |
| Dosage pH / désinfectant anormal | volume injecté du jour supérieur à 2 × la moyenne des jours précédents (facteur réglable, 3 jours observés minimum) | immédiat | non |
| Filtration non démarrée | filtration arrêtée pendant la plage prévue par le firmware (`pl_flt_start` / `pl_flt_stop`) | 15 min (réglable) | non |

L'alerte « Filtration non démarrée » ne fonctionne que si le firmware publie une plage ; elle est inactive en filtration continue ou si la plage est inconnue. Elle se résout dès que la filtration démarre, ou à la fin de la plage.
Elle peut aussi se déclencher si la filtration est volontairement arrêtée pendant la plage. Le facteur des alertes de dosage peut être ajusté pour limiter les faux positifs.

Les alertes « à surveiller » ne notifient que si l'option correspondante est activée. Quand la filtration est arrêtée, les alertes pH et ORP sont mises en pause (attribut `paused`) : leur état est conservé, rien n'est notifié et le compte à rebours est annulé.

## Notifications

Les notifications partent vers les téléphones choisis dans la configuration (application Home Assistant, Android ou iPhone). Chaque téléphone reçoit sa propre notification, avec le format de sa plateforme. Si l'envoi échoue sur l'un, les autres la reçoivent quand même. Un téléphone supprimé de Home Assistant, ou sans service de notification, déclenche une réparation.

| | Android | iPhone |
|---|---|---|
| Texte | HTML : libellés en gras, valeurs de pH et d'ORP colorées selon la qualité, avertissement en italique orange | Texte simple avec emojis |
| Couleur | Couleur d'accentuation de la notification | Fond de l'icône (notification de communication, pastille arrondie), glyphe blanc |
| Alertes | Priorité haute, canal « Flow.io alertes » | Niveau d'interruption réglable (urgent par défaut) |
| Toucher | Ouvre la fiche de l'équipement | Ouvre la fiche de l'équipement |
| Boutons | Reporter 24 h, Cuve remplie | Idem (iOS 2021.5 ou plus récent) |

Le titre reste sans emoji. L'icône est celle de l'entité (publiée par le firmware, ou choisie dans Home Assistant) ; sans icône, `mdi:pool` est utilisé pour que la couleur reste visible sur iPhone. Une notification remplace la précédente du même équipement ou de la même alerte, et toutes sont regroupées sous Flow.io.

L'application « HA TV Dashboard » (Android TV, identifiant d'application contenant `androidtv`) reçoit du texte simple : pas de HTML, de couleur, de bouton ni de suivi en direct. Les téléphones joignables, avec leur fabricant, modèle et système, figurent dans les diagnostics.

### Alertes

- Au déclenchement : message précédé de 🚨, couleur rouge, boutons d'action. Sur Android, priorité haute et message en gras rouge ; sur iPhone, niveau d'interruption réglable.
- Au retour à la normale : message précédé de ✅, couleur verte, niveau d'interruption « discret » sur iPhone, sans bouton.
- Sous le message, le récapitulatif (voir plus bas).

### Équipements

Dans **Configurer**, coche les équipements dont tu veux être prévenu. La liste reprend les `switch.<préfixe>_*` déjà connus de Home Assistant (filtration, pompes, relais, éclairage…). Rien n'est coché par défaut.

Exemple à l'arrêt :

```text
Filtration : arrêt à 22:07 par le contrôleur, durée 12 min

🧪 pH 7,21 🟢
🧪 ORP 720 mV 🟢
🌡️ Eau 24,5 °C
🌡️ Air 18,0 °C
📊 Pression 1,2 bar
🧴 Cuve pH 12,4 L (62 %) 🟢
🧴 Cuve désinf. 8,0 L (40 %) 🟠

⚠️ Filtration arrêtée : pH et ORP peu fiables
```

Au démarrage, la première ligne est par exemple « Filtration : démarrage à 21:55 par Benoît », sans durée.

- La première ligne (le titre) donne l'équipement, l'action, l'heure, l'auteur et, à l'arrêt seulement, la durée de fonctionnement.
- L'auteur vient d'une commande Home Assistant passée dans les 2 minutes qui précèdent le changement : le nom de l'utilisateur, « une automatisation ou un script », ou « Home Assistant ». Sans commande de ce genre, le changement vient du contrôleur (programmation ou commande locale) et la ligne indique « par le contrôleur ».
- La durée est calculée depuis l'heure du vrai démarrage, conservée sur disque et donc exacte même après un redémarrage de Home Assistant. Sans démarrage enregistré (équipement démarré avant cette fonction), elle n'est affichée que si l'équipement a démarré plus de 2 minutes après le démarrage de Home Assistant ; sinon la ligne indique « durée inconnue », car l'état restauré porte l'heure du redémarrage et non celle de la marche.
- Chaque changement se signale de nouveau, même s'il remplace la notification précédente.
- Les passages par `unavailable` ou `unknown` (redémarrage, perte de lien) ne notifient pas.
- Les cases « Notifier quand un équipement démarre » et « s'arrête » permettent de ne garder que l'un des deux.

### Récapitulatif

Sous chaque notification d'alerte ou d'équipement (option désactivable), chaque valeur occupe sa propre ligne : 🧪 pH et ORP, 🌡️ températures de l'eau et de l'air, 📊 pression, 🧴 cuves en litres et en pourcentage. Dans le suivi en direct, le pH et l'ORP partagent une ligne, comme les températures ; la pression et chaque cuve gardent leur propre ligne. Les mesures indisponibles sont omises. L'avertissement de filtration arrêtée est séparé du reste par une ligne vide. Les unités sont celles publiées par le firmware ; sans unité, le volume d'une cuve est en litres.

Les pastilles 🟢🟠🔴 du pH et de l'ORP suivent les plages de la section Qualité de l'eau. Celles des cuves passent au rouge sous le seuil d'alerte de cuve, à l'orange sous le double de ce seuil. Quand la filtration est arrêtée, une ligne ⚠️ prévient que le pH et l'ORP sont peu fiables. Les couleurs peuvent mal s'afficher en mode sombre sur Android.

### Suivi en direct de la filtration

Option **Suivre la filtration en direct** (désactivée par défaut). La filtration doit être cochée dans les équipements à notifier.

- La notification de démarrage (si « démarre » est coché) est envoyée tout de suite. Si la filtration tourne encore après 1 minute, la carte en direct la remplace sur l'écran verrouillé (Live Activity sur iPhone, Live Update sur Android). Le titre de la carte est « Filtration : en marche depuis HH:MM ».
- L'heure du vrai démarrage et son auteur sont conservés sur disque : après un redémarrage de Home Assistant, la carte, le chronomètre et la durée de la notification d'arrêt repartent de cette heure, pas de l'heure du redémarrage.
- Si le firmware publie une plage de filtration (`pl_flt_start`, `pl_flt_stop`), la carte affiche une barre de progression de cette plage et le temps restant, rafraîchis à l'intervalle choisi dans l'option **Intervalle de rafraîchissement du suivi en direct** (de 1 à 60 minutes, 15 par défaut). Sinon, elle affiche un chronomètre depuis le démarrage. Les deux ne se combinent pas. Dans les deux cas, le récapitulatif sous le titre est actualisé à cet intervalle.
- Pas de barre pour une filtration continue (1 440 minutes) ou quand le début égale la fin. La plage peut franchir minuit.
- La carte est retirée à l'arrêt, quand l'équipement devient indisponible, et quand il revient arrêté après un redémarrage de Home Assistant. Elle est suivie de la notification d'arrêt habituelle.
- Sur Android, la carte reste affichée quand on la touche (`sticky`) ; elle est retirée par l'intégration à l'arrêt ou à l'indisponibilité. Avec les notifications FCM, les cartes impossibles à livrer immédiatement sont abandonnées pour limiter le réaffichage d'une carte périmée ; la carte peut donc manquer jusqu'au prochain rafraîchissement si le téléphone est hors ligne.
- Les autres équipements gardent leurs notifications normales, sans délai.
- Exigences (documentation de l'application) : iOS 17.2 ou plus récent, Android 16 ou plus récent, Home Assistant 2026.7 ou plus récent. Un téléphone non compatible affiche une notification normale. iOS termine une Live Activity au bout de 8 heures, et Apple et Google limitent le nombre d'envois, d'où un intervalle de 15 minutes par défaut : en dessous de quelques minutes, iOS peut retarder ou abandonner des mises à jour. Sans plage publiée, le chronomètre tourne sur le téléphone sans aucun envoi, donc l'intervalle ne s'applique pas.
- Un rapport de bug de l'application Android signale que la barre de progression ne s'affiche pas toujours avec `live_update`.

### Boutons (Android et iPhone)

Chaque alerte qui se déclenche propose :

- **Reporter 24 h** : supprime les notifications de cette alerte pendant 24 h. Le capteur reste exact, son attribut `snoozed` l'indique. Le report est gardé en mémoire et disparaît au redémarrage de Home Assistant.
- **Cuve remplie** (alertes de cuve basse seulement) : appelle `flowio.refill_tank`. Le bouton n'agit que si le niveau est encore sous le seuil, pour qu'un appui accidentel ne réinitialise pas une cuve pleine.

Chaque appui reçoit une réponse qui remplace la notification. Les notifications de retour à la normale n'ont pas de bouton. Il n'y a volontairement aucun bouton de forçage.

## Services

Les services utilisent les entités du firmware (`select`, `number`, `button`) et donc ses validations. Le champ facultatif `prefix` n'est utile qu'avec plusieurs installations.

| Service | Rôle | Garde-fous |
|---|---|---|
| `flowio.force_equipment` | Force un équipement `on` ou `off` pendant N minutes | Durée limitée à 120 min et au maximum du firmware ; l'équipement doit figurer dans les choix du firmware ; la sélection et la durée doivent être confirmées par le firmware avant la commande ; contrôleur hors ligne refusé |
| `flowio.release_override` | Termine le forçage | Option `target` pour sélectionner l'équipement d'abord |
| `flowio.refill_tank` | Signale qu'une cuve (`ph` ou `disinfection`) a été remplie | `confirm: true` obligatoire |
| `flowio.reset_uptime` | Remet un compteur de marche à zéro (`filtration`, `ph`, `disinfection`, `fill`, `chlorine_generator`, `all`) | `confirm: true` obligatoire ; la référence des volumes injectés est réinitialisée pour ne pas fausser l'autonomie |

La sélection de l'équipement forcé est globale dans le firmware et partagée entre tous les utilisateurs : un service qui sélectionne un équipement modifie cette sélection pour tout le monde. Un appel accepté n'atteste pas que l'équipement tourne physiquement, et les protections restent dans le firmware.

```yaml
action: flowio.force_equipment
data:
  target: pd0
  state: "on"
  minutes: 15
```

Les valeurs possibles de `target` sont celles de `select.<préfixe>_pdm_ovr_target` ; une erreur les liste si la valeur est inconnue.

## Diagnostic et réparations

Deux minutes après le démarrage, puis toutes les 15 minutes, l'intégration vérifie l'installation et publie des réparations dans Paramètres → Système → Réparations :

- entités attendues introuvables (préfixe ou slots erronés, valeurs non publiées par le firmware), avec la liste ; les alternatives sont séparées par `|` et une seule suffit ;
- téléphone injoignable : un téléphone choisi a été supprimé de Home Assistant ou n'a plus de service de notification (à corriger dans Configurer) ;
- contrôleur redémarré au moins 3 fois en 24 h.

Le capteur `Redémarrages du contrôleur` compte les baisses de `sensor.<préfixe>_sys_upt_mn` et conserve les horodatages après un redémarrage de Home Assistant. Le premier relevé sert de référence : un redémarrage pendant que Home Assistant est arrêté n'est pas compté.

Pour dépanner, utilise Appareils et services → Flow.io → Télécharger les diagnostics. Le fichier contient la configuration (téléphones masqués, avec leur nombre et combien sont joignables), les seuils, les états et unités lus, l'historique des pompes et les entités manquantes. Pour suivre les notifications d'équipement, active le niveau debug de `custom_components.flowio` dans le journal de Home Assistant.

## Dépannage rapide

| Symptôme | Piste |
|---|---|
| Réparation « entités attendues introuvables » | Vérifie le préfixe, les slots et que les valeurs `data_*` sont activées dans le firmware |
| Le volume injecté reste en `estimation` | La racine MQTT est vide ou fausse, ou le topic n'est pas publié ; vérifie `flowio/ESP32-XXXXXX` avec un explorateur MQTT |
| Aucune notification | Vérifie qu'un téléphone est coché dans Configurer (aucun n'est coché par défaut), la réparation « téléphone injoignable » et, sur Android, le canal du téléphone ; sur iPhone, les réglages de notifications de l'application |
| Pas de notification d'équipement | Vérifie que l'équipement est coché, que « démarre » et « s'arrête » sont cochés, et active le niveau debug pour voir les changements d'état reçus |
| Pas de carte en direct au démarrage de la filtration | Avec le suivi en direct activé, la carte remplace la notification de démarrage après 1 minute de marche, seulement si la filtration tourne toujours |
| Pas de couleur sur iPhone | La couleur est le fond de l'icône d'une notification de communication ; elle exige une icône et un titre. Le texte lui-même n'est jamais coloré sur iPhone |
| « durée inconnue » à l'arrêt | Le démarrage n'a pas été enregistré (équipement démarré avant la mise à jour) et a eu lieu dans les 2 minutes qui suivent un redémarrage de Home Assistant |
| Aucun équipement dans la liste à cocher | Le contrôleur n'a pas encore publié ses `switch` dans Home Assistant, ou le préfixe est faux |
| Erreur de modèle `value_json.tank.remaining_ml` dans le journal | Capteurs `pd_ph_tnk_rem` et `pd_chl_tnk_rem` issus d'un ancien firmware, encore enregistrés dans Home Assistant. Supprime-les, et efface leur configuration retenue sur le broker. Les volumes de cuve utilisés par l'intégration sont les `data_*` |

## Documentation du projet et release

- [CLAUDE.md](CLAUDE.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/DECISIONS.md](docs/DECISIONS.md) et [CHANGELOG.md](CHANGELOG.md) décrivent le code, les choix faits et l'historique.
- [docs/CARTES.md](docs/CARTES.md) indexe la documentation des cartes, dont les fichiers restent dans [`cards/`](cards/).
- Un tag `vX.Y.Z`, identique à la version de `custom_components/flowio/manifest.json`, lance `.github/workflows/release.yml`. Il lance les tests des cartes (`cards/`), construit leur bundle, génère les mentions de licences des dépendances (`THIRD_PARTY_NOTICES.txt`), copie le tout dans l'intégration, crée `flowio.zip` et ouvre une release en brouillon, à publier à la main. Les cartes n'ont pas de version propre : leur bundle est reconstruit à chaque release de l'intégration.
