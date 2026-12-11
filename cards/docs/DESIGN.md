# Jauges, horaires et identité visuelle

Les deux cartes héritent du thème HA : surfaces, textes, pictogrammes, accents par catégorie, en-têtes teintés et encadrements modernes. Aucune dépendance HACS supplémentaire ni CDN. Les éléments restent sélectionnés explicitement dans display ; les modes et commandes adaptés à la désinfection suivent le mode actif du firmware.

Les jauges SVG/Lit proposent arc, indicateur d'aiguille et anneau. Les % de cuves sélectionnés utilisent des anneaux 0–100 depuis les capteurs firmware. Une donnée absente ou non numérique ne devient pas zéro. Une mesure hors échelle reste affichée avec ce statut ; seul le tracé est borné.

`visuals` est facultatif et règle le type de présentation des jauges : `tile`, `arc` ou `needle`. Les bornes viennent exclusivement des attributs `min`/`max` publiés par le firmware ; sans ces attributs, une jauge indique explicitement que son échelle est indisponible. La pression reste une tuile numérique, sans unité visible ; sa valeur est affichée telle que reçue, sans conversion, quelle que soit `visuals.pressure`. Quand la pression et les deux températures sont affichées en tuiles, les températures sont côte à côte dans un encadré de même hauteur que la pression. Aucune zone de qualité n'est calculée car l'unité source peut varier. Ces bornes ne sont ni des seuils de qualité, ni des limites matérielles, ni des recommandations de traitement. Une consigne pH/ORP est marquée uniquement si elle est sélectionnée, numérique et disponible. Hors échelle, la valeur reste affichée avec ce statut mais son repère n'est pas dessiné.

Les équipements et modes utilisent le composant natif `ha-switch` de Home Assistant. Les boutons d’action utilisent `ha-button`, les pictogrammes `ha-icon`, et le titre s’appuie sur la carte native de titre HA. Le dialogue Système s’ouvre par un badge bouton natif dans cet en-tête. Les styles adaptent les contrôles aux couleurs du thème HA et aux accents Flow.io. Les libellés « Démarrer » et « Arrêter » restent disponibles pour l’accessibilité. La confirmation et les commandes switch.turn_on/turn_off restent inchangées.

Quand le diagnostic réseau ou système est sélectionné, le badge « Système » apparaît avec les badges « Traitement » et « Alertes » et ouvre le dialogue correspondant. Sur téléphone, seule son icône est affichée. Les valeurs du dialogue emploient les icônes `icon` publiées par les entités firmware lorsqu’elles sont disponibles.

Les actions sélectionnées de remplissage pH/désinfectant sont des icônes à infobulle placées à côté des jauges de cuve correspondantes. Les actions de remise à zéro filtration/pH/désinfection sont placées sous leur durée respective dans « Horaires & durées », en bas à droite. Elles conservent leurs confirmations firmware ; leurs icônes ne remplacent pas les états et valeurs affichés.

Les couleurs distinguent les catégories sans inventer de conformité chimique. Les transitions sont courtes et désactivées selon prefers-reduced-motion, y compris dans les jauges. Pas d'animation permanente prétendant confirmer la rotation physique d'une pompe. Les historiques restent natifs HA et affichent une valeur Actuel distincte de la période.

Un thème peut définir flowio-water-color, flowio-air-color, flowio-ph-color, flowio-orp-color et flowio-pressure-color. Les autres couleurs viennent des variables de palette HA puis primary/accent.

Les tailles de police des cartes sont multipliées par `--fio-font-scale` (1,32 par défaut). La définir dans un thème ajuste globalement la lisibilité de toutes les cartes.

Voir docs/TIMING.md pour les horaires calculés et compteurs. Les tests couvrent géométrie, échelles, valeurs absentes, compteurs, sélections et actions simulées. Les captures clair/sombre et mobile/ordinateur utilisent des courbes simulées, pas des historiques HA réels. Vérifier ensuite le rendu dans une instance Home Assistant.
