# Fiches d’essai v1 · validation métier requise

Aucune variante officielle. Les valeurs suivantes sont des paramètres de simulation, à confirmer avec les joueurs. Chaque saisie porte sur une manche complète. Le responsable déclare des entiers de 0 à 9 999 par camp. Les totaux additionnent les manches validées. Tous les essais acceptent aussi un seuil entier personnalisé de 1 à 9 999. Aucun seuil par défaut.

|Version|Effectif|Saisie|Seuils proposés|Exemple au premier seuil et vainqueur|
|---|---|---|---|---|
|0-v1 Belote|2 équipes de 2|Total par équipe, annonces déjà incluses|200, 400, 600|110–80 puis 100–90 donne 210–170, A|
|1-v1 Rami|2 à 6|Pénalités individuelles|100, 200, 500|70–20 puis 35–40 donne 105–60, B|
|2-v1 Rami|2 à 6|Points individuels|100, 200, 500|70–20 puis 35–40 donne 105–60, A|
|3-v1 Domino|2 à 4|Points remportés|50, 100, 150|25–10 puis 25–15 donne 50–25, A|
|4-v1 Domino|2 équipes de 2|Points remportés|50, 100, 150|35–10 puis 20–15 donne 55–25, A|
|5-v1 Chkobba|2|Points avec bonus inclus|11, 21, 31|6–3 puis 5–4 donne 11–7, A|
|6-v1 Chkobba|2 équipes de 2|Points avec bonus inclus|11, 21, 31|6–3 puis 6–4 donne 12–7, A|

Pour chaque simulation, arrêt après validation dès qu’un camp atteint ou dépasse le seuil. Le plus grand cumul gagne sauf en pénalités où le minimum gagne. Les premiers ex æquo partagent la victoire. Une annulation ne donne aucun vainqueur. Tester systématiquement seuil moins un, égalité au seuil, dépassement, données invalides et correction avant clôture.

À décider pour chaque variante avant publication — effectifs, seuils, personnalisation, limites de saisie, franchissement, manche supplémentaire, égalités, interruption et exemples approuvés. Préciser aussi les contrats, annonces, capot et belote/rebelote, le sens des points au Rami, les points restants au Domino et les catégories, chkobbas et partages tunisiens. Les exemples ne constituent pas une validation de ces règles.
