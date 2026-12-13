# RACHMA · pilote local

## Français et العربية
Le bouton de langue en haut de chaque écran change le sens de lecture sans interrompre la saisie. Le navigateur conserve le choix si le stockage local est autorisé. Les noms de joueurs restent dans la langue de saisie.

## Accès depuis un téléphone
Sur un réseau privé de confiance, double-cliquer sur **RACHMA WiFi.cmd** après extraction. Garder la fenêtre ouverte. Le lanceur régénère QR-RACHMA.png et la copie autonome avec l’adresse actuelle du PC. Ouvrir « QR de la plateforme » sur le PC puis scanner avec un téléphone du même réseau. Fermer la console pour arrêter le partage. Les parties du fichier autonome ne sont pas transférées au serveur.

Si le PC change de réseau, relancer le partage et remplacer le QR imprimé. Une connexion VPN, un pare-feu ou un réseau invité isolant les appareils peuvent empêcher l’accès. Pour un QR utilisable hors du réseau local, déployer sur une adresse HTTPS stable puis afficher le QR depuis cette adresse. Le partage local utilise HTTP sans chiffrement.

Ouvrir **RACHMA.html** pour une partie sur cet appareil. L’historique dépend du stockage local autorisé par le navigateur. La version autonome n’est pas synchronisée avec le serveur.

## Version partagée
Sous Windows, extraire toute l’archive puis ouvrir **Lancer RACHMA.cmd**. Garder la console ouverte. Actualiser la page si le serveur démarre lentement. Sur une autre machine, installer Python 3.11 ou plus récent, puis exécuter dans le dossier du projet

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python server.py

Ouvrir http://127.0.0.1:8766/ et choisir un jeu. Le créateur garde seul la saisie. Pour tester un invité, ouvrir le lien d’invitation dans une fenêtre privée. Le pseudo de connexion ne réserve pas un joueur nommé sur la feuille. Un invité qui efface son cookie perd l’accès à son historique. Créer son compte avant de se déconnecter.

Dans Espace café, créer un compte, nommer le café et la table, ouvrir son QR puis imprimer ou enregistrer le PDF. Une table peut être désactivée. L’invitation d’une partie reste distincte de celle de la table. Une partie terminée reste consultable par les membres.

**Téléphones** — une adresse 127.0.0.1 désigne l’appareil courant. Pour un essai sur réseau privé de confiance, définir HOST sur l’adresse locale du PC et ouvrir le site via cette adresse sur les appareils avant de générer les QR. Utiliser des données fictives. Pour des QR durables, prévoir une URL HTTPS stable.

## Paramètres
Exporter les variables de .env.example dans l’environnement du processus. Le fichier n’est pas chargé automatiquement. ADMIN_UID et ADMIN_EMAIL doivent correspondre au même compte créé auparavant. Copier l’identifiant affiché dans Mon compte. Redémarrer. La console permet de bloquer des comptes, suspendre les variantes d’essai et consulter le journal.

Pour Web Push, installer pywebpush, fournir une paire VAPID P-256 (clé publique base64url, chemin privé PEM hors du dossier public, sujet mailto), définir HTTPS=1 derrière un proxy HTTPS. Activer depuis Notifications. Envoi à la clôture aux abonnements compatibles, sans garantie de livraison ni reprise. Test réel et configuration des fournisseurs encore nécessaires.

## Architecture et API
Interface HTML, CSS, JS, serveur Python, SQLite mono-instance. 001.sql et la table des sessions sont appliquées au démarrage. Sauvegarder la base serveur arrêté avant mise à jour. Les écritures se font en transaction immédiate. Les parties conservent la configuration de départ. Conserver les anciens moteurs en ajoutant de nouvelles versions. Les vues interrogent le serveur toutes les deux secondes.

POST JSON avec cookie HttpOnly. /home initialise l’invité. /register et /login acceptent email et password. /logout renouvelle la session. /create attend rule, names, target et éventuellement table. /view et /join reçoivent id, avec alias pour rejoindre. /add et /edit exigent id, version, points et index à partir de zéro pour la correction. /undo et /cancel prennent id et version. /seat reçoit venue et label. /table et /switch utilisent table. /admin, /block et /toggle exigent le compte administrateur. /subscribe reçoit sub, /read marque les notifications lues. GET /qr et /pdf reçoivent s, URL encodée. Erreurs JSON 400 ou 409.

## Vérifications
Exécuter python -m unittest -v et node --check app.js. Pour le scénario mobile sur une base jetable, installer Playwright pour Node et Edge, démarrer le serveur, puis lancer node e2e.cjs. python offline.py régénère la version autonome.

## Limites avant diffusion
Pilote français et arabe. Prévoir validation des variantes, gestion du personnel et des établissements indépendants, réinitialisation et vérification des comptes, transfert du responsable, gestion détaillée des annonces et catégories, politique de rétention, statistiques avancées et tests multi-appareils. Les corrections sont limitées aux parties ouvertes. L’administration ne publie aucune règle officielle. Les QR de table sont désactivables sans rotation automatique. Le manifeste et le service worker ne garantissent pas une installation sur tous les navigateurs.

Ne pas exposer directement le serveur de développement sur Internet. Pour le cloud, adapter le serveur à un environnement de production, limiter les requêtes, sécuriser les sessions et le cycle de vie des abonnements, intégrer sauvegardes, supervision et traitement durable des notifications. Tester la restauration et les droits avant tout lancement public.
