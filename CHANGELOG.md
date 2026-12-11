# Changelog

Les versions antérieures sont dans l'historique Git. Dates au format JJ/MM/AAAA.

Les versions publiées depuis 0.3.0 comportent un tag et une release GitHub. Les tags `v0.3.7` et `v0.3.8` ont eux aussi produit un `flowio.zip` depuis le workflow de release intégré.

## 0.6.3 — 11/12/2026 (non publiée)

- Carte Piscine : encarts de pression et de températures plus compacts et de même hauteur ; les températures eau et air sont côte à côte lorsqu'elles sont affichées en tuiles avec la pression.
- Suivi en direct sur Android : les cartes FCM impossibles à livrer immédiatement ne sont plus conservées en attente, pour limiter le réaffichage d'une ancienne carte après l'arrêt de la filtration.

## 0.6.2 — 10/12/2026

- Application « HA TV Dashboard » (Android TV, `app_id` contenant `androidtv`) : notifications en texte simple, sans HTML, sans boutons et sans carte de suivi en direct. Détection fondée sur l'identifiant d'application, non vérifiée sur un vrai appareil.
- Diagnostics : fabricant, modèle, système, versions et type TV de chaque téléphone joignable.

## 0.6.1

- Suivi en direct : récapitulatif organisé par catégorie, avec une ligne distincte pour chaque cuve.
- Carte Piscine : correction de l'espace excessif entre la qualité de l'eau et les cuves sur grand écran ; les quatre encarts sont régulièrement espacés.

## 0.6.0 — 05/12/2026

- Suppression de la carte inachevée `custom:flowio-pool-dashboard-card`. Remplacer son type par `custom:flowio-pool-card` dans les tableaux de bord concernés.
- Fiche appareil Flow.io : lien vers l'appareil MQTT du contrôleur et ses entités, sans duplication.
- Carte Piscine : disposition adaptée à la largeur, avec quatre colonnes sur grand écran pour la qualité de l'eau, les cuves, les équipements et les modes. Les cuves restent côte à côte ; la pression et les températures sont placées dessous, les deux températures dans un même encart.
- Carte Piscine : titres intégrés aux encarts, espacement harmonisé et titre principal rapproché du contenu. La pression est affichée sans conversion ni unité visible, sous forme de valeur numérique plutôt que de jauge.
- Carte Piscine : le dialogue Système s'ouvre depuis un badge dans l'en-tête, à côté de Traitement et Alertes ; seul son pictogramme apparaît sur téléphone.

## 0.5.5 — 05/12/2026

- Carte Piscine : le volume de désinfectant injecté reste affiché quand le type de désinfection est « Désactivé ». Le firmware passe à ce type dès que la pompe de désinfectant est forcée en manuel, ce qui masquait le volume.
- Traduction anglaise : l'entité `io_psi` s'appelle « Water Pressure » au lieu de « PSI ».

## 0.5.4 — 28/11/2026

- Suivi en direct de la filtration : en filtration manuelle (`pl_modes_auto` à « off »), la plage calculée n'est plus affichée et la carte utilise le chronomètre ; en automatique, elle affiche la barre de progression. Un changement de mode pendant la marche met la carte à jour.
- Carte en direct : le récapitulatif est compacté (une ligne par catégorie : pH et ORP, eau et air, pression, cuves) pour ne plus être coupé avant la cuve de désinfectant.
- Carte Piscine : le clic sur le libellé d'un mode ouvre les détails de l'entité dans Home Assistant.
- Modes : ajout d'un léger effet coloré au survol, cohérent avec les équipements.
- Suivi en direct : le récapitulatif est désormais rafraîchi à l'intervalle choisi aussi en mode chronomètre (il restait figé, seule la barre de progression était renvoyée).

## 0.5.3 — 22/11/2026

- Alerte « Filtration non démarrée » : la réévaluation de chaque minute s'exécutait hors de la boucle d'événements de Home Assistant, ce qui levait l'erreur « async_write_ha_state from a thread other than the event loop » dans le journal ; elle s'exécute maintenant dans la boucle.

## 0.5.2 — 22/11/2026

- Documentation : README remis en cohérence pour l'affichage dans HACS. La note « Passage à la 0.3 » est retirée, le nom d'installation est « Flow.io », la liste des cartes renvoie à leur catalogue. Aucun changement de code.

## 0.5.1 — 21/11/2026

- Notifications persistantes : la notification de démarrage de la filtration est envoyée tout de suite, puis remplacée par la carte en direct après 1 minute de marche (auparavant, rien pendant cette minute, et aucune notification de démarrage si la filtration s'arrêtait avant).
- Titre de la carte en direct : « Filtration : en marche depuis HH:MM » au lieu de « démarrage à HH:MM par … » figé.
- L'heure et l'auteur du vrai démarrage sont conservés sur disque : après un redémarrage de Home Assistant, la carte, le chronomètre et la durée à l'arrêt ne repartent plus de l'heure du redémarrage.
- À la mise à jour, une filtration déjà en marche n'a pas d'heure enregistrée ; le suivi utilise l'ancien comportement jusqu'au prochain démarrage.

## 0.5.0 — 21/11/2026

- Nouvelle alerte « Filtration non démarrée » : prévient quand la filtration reste arrêtée alors que la plage prévue par le firmware est en cours. Délai réglable (15 min par défaut) par une nouvelle entité `number`.
- Nouvelles alertes « Dosage pH anormal » et « Dosage désinfectant anormal » : le volume injecté du jour dépasse un facteur (2 par défaut, réglable) de la moyenne des jours précédents, après 3 jours observés. Détecte une fuite, un siphonnage ou une sonde défaillante sans limite côté firmware.
- L'alerte de filtration peut aussi se déclencher en cas d'arrêt volontaire pendant la plage ; le facteur de dosage peut nécessiter un ajustement pour limiter les faux positifs.
- Nouvelle option « Intervalle de rafraîchissement du suivi en direct » (Configurer → notifications) : minutes entre deux envois de la barre de progression, de 1 à 60, 15 par défaut. Prise en compte à l'enregistrement des options.
- Suivi en direct de la filtration : sur Android, la carte reste affichée quand on la touche (`sticky`) ; auparavant ce geste pouvait la fermer alors que la filtration tournait toujours.
- Nouveaux capteurs « Tendance pH (24 h) » et « Tendance ORP (24 h) » : dérive sur 24 h, dérive sur 7 jours et stabilité en attributs, calculées sur les mesures filtration en marche.

## 0.4.2 — 21/11/2026

- Notifications persistantes : après un redémarrage de Home Assistant pendant la marche, le suivi de filtration reprend dès que l’interrupteur repasse de indisponible à en marche (auparavant ce retour était ignoré, la carte n’apparaissait qu’au cycle suivant).
- Carte Tableau de bord : mise en page compacte adaptée aux largeurs Home Assistant, panneaux hauteur minimale, modes et horaires repliés par défaut, et télémétrie détaillée masquée par défaut mais toujours activable dans l’éditeur.

## 0.4.1 — 21/11/2026

- Notifications persistantes : le suivi de filtration est désormais reprogrammé si Home Assistant ou l’intégration redémarre pendant la marche, et reste compatible lorsque les notifications de démarrage ordinaires sont désactivées.
- Configuration : options regroupées en trois écrans guidés — contrôleur, notifications et équipements surveillés — avec les réglages existants conservés entre les étapes.
- Cartes : nouvelle `custom:flowio-pool-dashboard-card`, utilisant les mêmes données, options, commandes et éditeur que la carte Piscine, avec une présentation trois colonnes plus aérée.

## 0.4.0 — 21/11/2026

- Cartes : démos, tests E2E, exemples et documentation alignés sur la configuration partagée `flowio/config` ; les anciens champs `entity_prefix`, `mqtt_topic`, `tank_slots` et `runtime_slots` sont rejetés et retirés des configurations livrées.
- Cartes : bornes de jauge exposées correctement, libellés pH/ORP conservés pour l’accessibilité, configuration d’éditeur nettoyée avant réémission et `device_slot` configurable sans fuite des slots internes.
- Carte Piscine : l’état réel de la pompe désinfectant reste visible même si le type de traitement est absent, indisponible ou désactivé ; sa commande reste bloquée tant que la cible ne peut pas être déterminée.
- Traduction : les noms anglais publiés par le firmware pour les équipements, modes et alarmes sont rendus en français dans les cartes ; les noms personnalisés distincts restent intacts.
- CI : tests Playwright et audit des dépendances de production ajoutés aux workflows de contrôle et de release.
- Notifications : présentation plus aérée, avec une valeur par ligne, couleurs/icônes conservées et même récapitulatif dans les notifications persistantes ; tous les textes suivent la langue Home Assistant via les fichiers de traduction.
- Outillage : version racine du `package-lock.json` synchronisée avec `cards/package.json`.

## 0.3.8 — 15/11/2026

- Correction du blocage potentiel de la grille de tuiles, notamment dans la carte Modes.
- Réinitialisation du chargement des tuiles après déconnexion et rejet des résultats de création obsolètes.
- Synchronisation native des tuiles stabilisée, sans double montage ni réaffectation identique de `hass`.

## 0.3.7 — 15/11/2026

- Jauges : les bornes `min`/`max` des sondes et de la carte piscine viennent exclusivement des attributs du firmware ; les échelles locales et les seuils de qualité codés en dur sont retirés des cartes.
- Cartes Lovelace intégrées au dépôt : le code source est dans `cards/`, copie du commit `9977463` du dépôt `christophebelmont/flowio-home-assistant-cards` (licence MIT). Ce dépôt d'origine n'est pas modifié.
- Les cartes n'ont plus de version propre : `cards/package.json` est figé à `1.0.0` et le bundle est reconstruit à chaque release de l'intégration, avec la version de l'intégration.
- Nettoyage de `cards/` (commit `91428a2`) : retrait de `hacs.json`, du changelog et des notes de release des cartes, de leurs workflows et consignes Copilot, de `docs/RELEASE.md`, `docs/HACS.md`, `docs/HACS-TROUBLESHOOTING.md`, de `scripts/` et des fichiers `.DS_Store`.
- Workflow de release (`b8f226a`, `75145ce`, `4fd67dc`) : le build part de `cards/` et plus d'un dépôt externe (`CARDS_REPO` et `CARDS_REF` supprimés). Le workflow génère lui-même les mentions de licences des dépendances (`THIRD_PARTY_NOTICES.txt`) et les ajoute au bundle ; le script `prepare-release.mjs` et le script `release:prepare` sont supprimés. Le workflow a ensuite produit avec succès les archives `v0.3.7` et `v0.3.8`.
- Documentation : nouvel index `docs/CARTES.md`. README, README des cartes, CLAUDE.md, ARCHITECTURE et DECISIONS mis à jour. Le README ajoute le dépannage de l'erreur `value_json.tank.remaining_ml`.

## 0.3.6 — 14/11/2026

- Suivi en direct limité à la filtration. L'éclairage et les autres équipements reçoivent leur notification de démarrage tout de suite, sans le délai de 60 secondes. La filtration doit être cochée dans les équipements à notifier.
- Libellé et description de l'option « Suivre la filtration en direct » mis à jour (en, fr, strings).

## 0.3.5 — 14/11/2026

- « Durée inconnue » : le repère est le démarrage de Home Assistant (`PROCESS_START`, instant d'import du module) et non plus le chargement de l'intégration. Enregistrer les options recharge l'intégration : une durée devenait « inconnue » si l'équipement démarrait dans les 2 minutes qui suivaient.

## 0.3.4 — 14/11/2026

- Suivi en direct de la filtration : barre de progression de la plage prévue (`sensor.<préfixe>_pl_flt_start` et `pl_flt_stop`, heures décimales, attribut `scheduled_minutes`), avec le temps restant, rafraîchie toutes les 15 minutes. Le chronomètre est abandonné dans ce cas, car il ne se combine pas avec une barre figée. Pas de barre pour une filtration continue ; la plage peut franchir minuit.
- Récapitulatif : ligne 🧴 des cuves, volume restant et pourcentage, avec pastille selon le seuil d'alerte de cuve.

## 0.3.3 — 14/11/2026

- Suivi en direct : la carte n'est créée que si l'équipement tourne encore après 60 secondes (iOS limite les démarrages d'activités par notification).
- La carte est retirée quand l'équipement devient indisponible, et quand il revient arrêté après une indisponibilité (redémarrage de Home Assistant).

## 0.3.2 — 14/11/2026

- iPhone : icône de secours `mdi:pool` quand l'équipement n'en a pas, pour que la couleur (fond de l'icône d'une notification de communication) reste visible ; glyphe blanc envoyé explicitement.
- Android : retour à `<span style="color: …">`, la balise de l'exemple de la documentation officielle, à la place de `<font color>`.

## 0.3.1 — 14/11/2026

- Récapitulatif avec emojis : 🧪 pH et ORP avec pastille 🟢🟠🔴, 🌡️ eau et air, 📊 pression, ⚠️ avertissement quand la filtration est arrêtée. Le titre reste sans emoji.
- Alertes : message précédé de 🚨 au déclenchement et de ✅ au retour à la normale, en gras et coloré sur Android.
- Nouvelle option « Suivre en direct » (Live Activities iPhone et Live Updates Android), désactivée par défaut, avec chronomètre depuis le démarrage. Restreinte à la filtration en 0.3.6.

## 0.3.0 — 14/11/2026

### Changement de configuration

- Le champ « Service de notification » (`notify_service`) est supprimé, sans repli. Il est remplacé par une liste de téléphones (appareils de l'application mobile Home Assistant). Les groupes `notify` ne sont plus utilisés. La version de l'entrée de configuration passe à 2 : la migration supprime `notify_service` ; aucun téléphone n'est choisi après la migration, il faut les cocher dans Configurer.
- La réparation « service de notification introuvable » et son flux de correction sont remplacés par « téléphone injoignable », sans correction guidée. L'ancienne réparation est supprimée au démarrage.
- Diagnostic : les téléphones sont masqués ; le nombre de téléphones choisis et joignables est indiqué.

### Notifications par plateforme

- Chaque téléphone reçoit sa propre notification, avec le format de sa plateforme. Un échec sur un téléphone n'empêche pas les autres.
- Android : HTML (gras, couleurs selon la qualité), canal, priorité haute pour les alertes, `clickAction`.
- iPhone : texte simple, `url`, niveau d'interruption, couleur du fond de l'icône.
- Nouvelles options : notifier les démarrages, notifier les arrêts, ajouter le récapitulatif, niveau d'interruption iPhone des alertes (discret, normal, urgent).
- Durée à l'arrêt : « durée inconnue » quand le démarrage n'a pas pu être observé de façon fiable (démarré dans les 2 minutes qui suivent le démarrage de Home Assistant), au lieu d'une durée trompeuse.
- Récapitulatif : ligne d'avertissement quand la filtration est arrêtée (pH et ORP peu fiables).

## 0.2.5 — 14/11/2026

- Notifications d'équipement : l'option `alert_once` est retirée. Comme un démarrage et un arrêt d'un même équipement partagent le même tag, un démarrage qui remplace la notification d'arrêt restait silencieux. Chaque changement se signale de nouveau.
- Icône et logo Flow.io pour Home Assistant : dossier `custom_components/flowio/brand/` (`icon.png`, `icon@2x.png`, `logo.png`, `logo@2x.png`), pris en compte par Home Assistant 2026.3 ou plus récent.
- iPhone : les alertes qui se déclenchent utilisent le niveau d'interruption « time-sensitive » (elles traversent le mode Concentration) et le retour à la normale le niveau « passive » (sans réveiller l'écran). Le niveau n'est pas envoyé à un appareil Android connu.
- Documentation : les boutons « Reporter 24 h » et « Cuve remplie » sont bien proposés sur iPhone (actions intégrées aux notifications depuis iOS 2021.5). Le README disait à tort qu'iOS ne les supportait pas.

## 0.2.3 et 0.2.4 — 14/11/2026

Ajustements du workflow de release et du manifest faits à la main par le propriétaire. Voir l'historique Git.

## 0.2.2 — 14/11/2026

### Notifications plus lisibles

- Notifications d'équipement : tout sur la première ligne (le titre), par exemple « Filtration : arrêt à 22:07 par le contrôleur, durée 12 min » ou « Filtration : démarrage à 21:55 par Benoît ». L'auteur peut être un utilisateur, « une automatisation ou un script », « Home Assistant » ou « le contrôleur ». La durée n'apparaît qu'à l'arrêt.
- L'icône de la notification est celle de l'entité (attribut `icon`, sinon icône du registre d'entités). Plus d'emoji dans ces titres.
- Chronomètre Android retiré : c'était la seule différence entre les notifications de démarrage et d'arrêt, et les démarrages n'arrivaient pas.
- Récapitulatif sous le titre, pour les équipements et pour les alertes : pH et ORP, eau et air, pression. La ligne de filtration est supprimée.
- Journal de débogage (`custom_components.flowio`) pour suivre les changements d'état reçus.
- Seuls `flowio.force_equipment` et `flowio.release_override` comptent comme commandes d'équipement pour déterminer l'auteur ; `refill_tank` et `reset_uptime` n'y sont plus pris en compte.
- README, CLAUDE.md et CHANGELOG mis à jour.

### Design (Android)

- Dans le récapitulatif, les libellés sont en gras et les valeurs de pH et d'ORP sont colorées selon la qualité : vert (bon), orange (moyen), rouge (mauvais). Utilisé seulement si le service `notify.mobile_app_*` correspond à un appareil Android connu ; sinon texte simple.
- Toucher une notification d'équipement ouvre la fiche de l'équipement.
- Les notifications d'équipement ne sonnent qu'une fois quand elles en remplacent une autre (`alert_once`). Retiré en 0.2.5.

## 0.2.1 — 13/11/2026

Publiée le 13/11/2026 (workflow de release et manifest modifiés par le propriétaire). Voir l'historique Git.

## 0.2.0 — 12/11/2026

La version 0.1.1 avait déjà été publiée le 12/11/2026 ; tout ce qui suit est donc dans la 0.2.0.

### Notifications enrichies (`64079a5`)

- Notifications d'équipement : titre « 🟢 / ⚪ nom », heure, durée de marche ou d'arrêt, chronomètre Android au démarrage.
- Ligne de contexte ajoutée aux alertes et aux notifications d'équipement : température de l'eau, pH, ORP, état de la filtration.
- Alertes : couleur rouge et priorité haute au déclenchement, verte au retour à la normale. Canaux Android « Flow.io alertes » et « Flow.io équipements ». Regroupement par installation.
- Couleurs, icônes, canaux et chronomètre uniquement avec un service `notify.mobile_app_*`.

### Notifications de changement d'état des équipements (`cbfc273`)

- Nouveau champ dans Configurer : cases à cocher des `switch.<préfixe>_*` à notifier. Rien de coché par défaut.
- Les passages par `unavailable` ou `unknown` sont ignorés.
- Nouveau fichier `device_notifications.py`.

### Exemple de racine MQTT (`42d47dc`)

- L'exemple du champ passe de `flowio/abcd` à `flowio/ESP32-XXXXXX` (traductions en et fr).

### Préfixe (`8e41120`)

- Le préfixe est normalisé (minuscules, espaces et `_` final retirés) et validé (`^[a-z0-9]+(?:_[a-z0-9]+)*$`), à l'ajout et dans Configurer.
- Le tag des notifications contient le préfixe : `flowio_<préfixe>_<alerte>`.
- Messages d'erreur `invalid_prefix` et `invalid_mqtt_root` en en et fr.

## 0.1.1 — 12/11/2026

Publiée le 12/11/2026. Contenu détaillé : voir l'historique Git (tag `v0.1.1`).

## 0.1.0 — 11/11/2026

Première version publiée.
