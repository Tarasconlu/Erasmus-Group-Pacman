# Guide & Mémoire Persistante de l'Agent IA (agent.md)

Ce document sert de **mémoire persistante**, de **feuille de route** et de **guide strict** pour l'agent IA (Antigravity). Il doit être consulté et maintenu à jour à chaque étape du projet Pac-Man AI.

---

## 1. Protocole de Décision et de Communication (Règle Fondamentale)

Avant toute action ou décision :
1. **Consulter d'abord le document de spécification officiel** : `Document/AI-Proj1-Pac-Man 2.pdf`. Toutes les règles du jeu, constantes, interfaces et critères d'évaluation y sont consignés.
2. **Consulter l'utilisateur** lorsqu'un problème technique survient, qu'un choix d'implémentation est laissé libre (ex. : choix du thème visuel, design précis de l'UI), ou en cas d'ambiguïté.
3. **Valider avant de coder** : Aucune implémentation de logique métier complexe n'est entamée sans confirmation ou étape de cadrage préalable.

---

## 2. Contraintes Absolues et Règles Intangibles

Pour éviter tout écart technique, l'agent **doit impérativement** respecter les règles suivantes :

### A. Règle d'Architecture : "The Model Does Not Know Pygame"
- **Interdiction formelle** d'importer `pygame` dans :
  - `src/pacman/model/` (cartes, entités, grille, état du jeu `GameState`, personnalités).
  - `src/pacman/search/` (algorithmes de recherche DFS, BFS, A*, Greedy).
  - `src/pacman/agents/` (agent réflexe, minimax, alpha-beta, expectimax, fonction d'évaluation).
- **Seuls autorisés à importer Pygame** :
  - `src/pacman/view/` (`Renderer`, `ControlPanel`, `KeyboardController`).
  - La boucle de jeu principale (`game.py`, `main.py`).
- *Raison* : Le modèle doit pouvoir être dupliqué des milliers de fois par seconde en mémoire sans surcoût graphique, testé unitairement et exécuté en mode headless (`--headless`) pour les benchmarks.

### B. Gestion des Constantes
- **Toutes** les constantes (vitesses, timers, scores, dimensions, seuils) doivent être définies dans `src/pacman/config.py` (conformément à la Table 8 du sujet).
- **Aucune valeur magique en dur** dans le code.

### C. Mécaniques de Déplacement & Recherche
- **Grille orthogonale** : 4 directions (Haut, Gauche, Bas, Droite). Aucun mouvement diagonal.
- **Prise de décision** : Uniquement au centre exact des tuiles (`tile centre`). Entre deux tuiles, l'affichage interpole la position en pixels pour un mouvement fluide.
- **Ordre d'expansion des nœuds et de bris d'égalité** : Toujours **Up, Left, Down, Right** (Haut, Gauche, Bas, Droite) pour assurer la reproductibilité des algorithmes de recherche.
- **Demi-tours des fantômes (Reversals)** :
  - Un fantôme ne fait **jamais** demi-tour de son propre chef. La tuile située immédiatement derrière lui est bannie lors du premier pas de recherche.
  - Demi-tour forcé **uniquement** lors d'un changement d'état (Scatter $\leftrightarrow$ Chase, ou passage à Frightened). Aucun demi-tour à la fin de l'état Frightened.
- **Cible inaccessible** : Si la tuile visée par un fantôme est un mur ou hors limites, le fantôme cible la tuile praticable la plus proche.

### D. Modèle de Simulation pour l'IA (`GameState`)
- `GameState` doit être immuable ou copiable proprement (`copy()`) : `successor(agent, action)` renvoie un nouvel état sans modifier l'original.
- **Modèle simplifié de recherche** : Dans `successor`, chaque agent avance d'exactement 1 tuile et les minuteurs comptent en coups (vitesses continues ignorées lors de l'exploration de l'arbre).
- **Perception partielle** : `GameState.observe(r)` ne conserve que les fantômes à distance de Manhattan $\le r$ (défaut $r=8$). Les fantômes hors de portée sont masqués à l'agent Pac-Man.

### E. Exigences sur les Labyrinthes (`maps/`)
- Chaque carte doit posséder : 1 maison de fantômes, 4 énergiseurs, au moins 1 paire de warp tunnels, au moins 170 dots.
- **Aucun cul-de-sac** : chaque tuile couloir doit posséder au moins 2 voisins praticables.
- Connexité obligatoire depuis le départ de Pac-Man.
- Rejet explicite avec ligne et colonne de toute carte invalide.

### F. Performance & Qualité (Definition of Done)
- Boucle de jeu calée à **60 FPS**.
- `uv run pacman` doit démarrer instantanément et sans erreur.
- Code propre, typé, documenté (docstrings pour toutes les fonctions/classes publiques), sans code de debug résiduel.
- Tous les assets déclarés dans `assets/ASSETS.md` avec source et licence.
- Rapport LaTeX (`docs/documentation.tex`) synchronisé et PDF compilé (`docs/documentation.pdf`).

### G. Règle d'or de vérification : Toujours tester avant de valider
- **Tester systématiquement chaque modification avant de la présenter** à l'utilisateur.
- Vérifier le fonctionnement en conditions réelles et dans les différents répertoires de travail (depuis `Project/` et depuis le répertoire parent).
- Ne jamais supposer qu'un chemin relatif ou un module fonctionne sans une exécution de test préalable.

---

## 3. Feuille de Route & Suivi des Tâches (TODO / Status)

### Phase 0 : Initialisation & Mise en place du Projet [EN COURS]
- [x] Initialiser le dépôt git (`git init`, branche `main`).
- [x] Initialiser l'environnement virtuel et le projet via `uv` (Python 3.12, Pygame).
- [x] Créer l'architecture des dossiers (`maps/`, `assets/`, `docs/`, `results/`, `src/pacman/...`).
- [x] Configurer `.gitignore` complet.
- [x] Créer `assets/ASSETS.md` (template d'attribution).
- [x] Centraliser les constantes dans `src/pacman/config.py` (Table 8 & Table 7).
- [x] Intégrer le template officiel de documentation LaTeX dans `docs/`.
- [x] Rédiger le fichier mémoire `agent.md`.
- [ ] Réaliser le premier commit git de mise en place (`feat: initial project structure and configuration`).

---

### Phase 1 : Jeu Jouable en Mode Manuel (Base & Sprint 1) [TERMINÉ & JOUABLE]
- [x] **US1.0 : Squelette du jeu**
  - Boucle Pygame à 60 FPS propre dans `src/pacman/game.py` pouvant être fermée proprement.
- [x] **US1.1 : Chargement et validation de carte**
  - Parser de fichiers de carte (`maps/classic.txt`, `maps/small.txt`).
  - Validation stricte des critères (connexité, absence de cul-de-sac, composants obligatoires) avec rapport d'erreurs (ligne, col).
  - Méthodes `Maze.is_walkable(tile, agent)` (porte réservée aux fantômes) et `Maze.neighbours(tile)` (ordre : Up, Left, Down, Right, gestion du warp tunnel).
- [x] **US1.2 : Déplacement de Pac-Man au clavier**
  - Contrôle clavier fluide (touches fléchées et ZQSD/WASD), arrêt aux murs, interdiction de la maison des fantômes.
  - Traversée bidirectionnelle des warp tunnels.
  - Animation du sprite ($\ge 3$ frames d'ouverture de bouche) orientée selon le déplacement.
- [x] **US1.3 : Collecte, Score, Vies et Victoire**
  - Consommation des pastilles (+10 pts) et énergiseurs (+50 pts).
  - Apparition du fruit bonus (+100 pts) à 70 et 170 pastilles pendant 9 secondes.
  - Affichage HUD permanent du score et des 3 vies.
  - Détection de victoire (toutes pastilles/énergiseurs mangés), écran de victoire et possibilité de relancer une partie (touche R).
  - Pause fonctionnelle avec la touche ESPACE (`US0.0`).
- [x] **US1.4 : Thème visuel et pack d'assets**
  - Rendu graphique vectoriel soigné rétro-arcade (Pac-Man orienté et animé, pastilles lumineuses, énergiseurs clignotants, cerises, murs néon).
  - Documentation dans `assets/ASSETS.md`.
- [x] **US1.5 : Écran de démarrage & Effets sonores (Optionnel / Bonus équipe de 2)**
  - Écran de démarrage avec message "READY! Press SPACE to start" et rappel des commandes.
  - Sons synthétisés rétro (mastication pastille waka-waka, énergiseur, fruit, victoire).
  - Touche de coupure du son (M) avec indicateur HUD.
- [x] **US1.6 : Documentation v1 & README**
  - Chapitres 1, 2, 3, 6, 7 du rapport LaTeX complétés dans `docs/documentation.tex`.
  - `README.md` complet avec instructions d'exécution et de contrôle.

---

### Phase 2 : Intelligence des Fantômes (Recherche & Sprint 2) [FONCTIONNEL EN JEU]
- [x] **US2.1 : Sortie de la maison & Déplacement / Capture**
  - Sortie échelonnée (Blinky dehors, Pinky à 0, Inky à 30, Clyde à 60 dots).
  - Déplacement continu à vitesse normale (7.1 tuiles/s), gestion des intersections.
  - Capture de Pac-Man (-500 pts, perte d'une vie, réinitialisation des positions, écran Game Over).
- [x] **US2.2 : Recherche non-informée (DFS & BFS)**
  - Interface `PathFinder` sans dépendance à Pygame.
  - BFS garantissant le plus court chemin.
  - Ordre d'expansion fixe (Up, Left, Down, Right), tuile arrière bannie au 1er pas.
  - Comptage des nœuds explorés et longueur du chemin.
- [x] **US2.3 : Recherche informée (A\*)**
  - Implémentation de A* avec heuristique de distance de Manhattan.
  - Même interface, ordre d'expansion et gestion de la tuile arrière.
- [x] **US2.4 : Personnalités des 4 fantômes**
  - Classes distinctes implémentant l'interface `Personality` :
    - Blinky : cible directe Pac-Man.
    - Pinky : cible 4 tuiles devant Pac-Man.
    - Inky : vecteur doublé depuis Blinky via pivot 2 tuiles devant Pac-Man.
    - Clyde : cible Pac-Man si distance $\ge 8$, sinon coin de repli bas-gauche.
  - Overlay affichant les tuiles cibles dans la couleur du fantôme.
- [x] **US2.5 : Machine à états des fantômes**
  - Alternance Scatter / Chase selon le calendrier (7s / 20s / 7s / 20s / 5s / 20s / 5s / $\infty$).
  - Sortie échelonnée officielle après réapparition (Blinky dehors, Pinky à 1.0s/7 dots, Inky à 3.5s/17 dots, Clyde à 6.0s/32 dots) avec animation de rebond dans la maison.
  - État Frightened (6s, demi-vitesse, issue aléatoire, clignotement 2s, pause du mode global, score 200/400/800/1600).
  - État Eaten (yeux regagnant la maison par le chemin le plus court, résurrection).
  - Demi-tours instantanés sur changement d'état (et aucun à la fin de Frightened).
- [x] **US2.6 : Panneau de contrôle v1 & Tracé des chemins**
  - Sélection en direct DFS / BFS / A* / Greedy (touches 1, 2, 3, 4).
  - Touche O / TAB pour afficher/masquer l'overlay des chemins et des cibles.
  - Affichage des statistiques de recherche par fantôme (nœuds explorés, longueur de chemin, temps en ms, état).
- [x] **US2.7 : Greedy Best-First Search (Optionnel / Bonus)**
  - Recherche gloutonne basée uniquement sur l'heuristique Manhattan, intégrée au panneau de contrôle.
- [x] **US2.8 : Comparatif expérimental des algorithmes de recherche**
  - Benchmark sur 25 paires départ/cible fixes (longueur, nœuds, temps) via `scripts/benchmark_search.py` exporté dans `results/search_benchmark.csv`.
  - Rédaction des sections 4.3 et 5.1 du rapport dans `docs/documentation.tex`.

---

### Phase 3 : Intelligence de Pac-Man (Mode Autonome & Sprint 3) [TERMINÉ & POLI]
- [x] **US3.1 : Infrastructure du mode autonome & Perception**
  - Interface `PacManController`.
  - Implémentation de `GameState` et `GameState.observe(radius)`.
  - Touche d'activation du mode autonome (`V`) et mode CLI (`--ai` / `--headless`).
  - Overlay visuel du disque de perception Manhattan (`I`) et mise en évidence des fantômes détectés.
  - Timeout configurable (défaut 3 minutes).
- [x] **US3.2 : Fonction d'évaluation & Agent Réflexe**
  - Fonction d'évaluation pondérée dans `src/pacman/agents/evaluation.py` (score, pénalité nourriture restante, distance réelle au plus court chemin vers la nourriture, danger continu des fantômes actifs, poursuite des fantômes apeurés).
  - Agent Réflexe jouant le coup maximisant l'évaluation à 1 coup sans coup illégal ni suicide évident.
- [x] **US3.3 : Minimax avec profondeur paramétrable**
  - Pac-Man = MAX, fantômes perçus = MIN.
  - Profondeur $d_1$ configurable ($1 \dots 4$).
  - Cas sans fantôme perçu (arbre réduit aux déplacements de Pac-Man).
  - Mesure du temps et des nœuds explorés.
- [x] **US3.4 : Élagage Alpha-Bêta**
  - Minimax avec coupures $\alpha$ / $\beta$.
  - Mêmes décisions que Minimax avec $\le$ nœuds explorés (y compris avec ajustement racine anti-oscillation via `alpha = best_val - adj`).
- [x] **US3.5 : Panneau de contrôle v2 complet**
  - Sélection en temps réel de tous les contrôleurs Pac-Man et de toutes les IA fantômes.
  - Ajustement dynamique de la profondeur $d$ et du rayon $r$.
  - Bouton de redémarrage et affichage complet des métriques.
- [ ] **US3.6 : Expectimax (Optionnel / Bonus)**
  - Nœuds de chance pour les fantômes avec probabilités uniformes.
- [x] **US3.7 : Mode Headless, Expérimentations & Polissage Anti-Ping-Pong**
  - Option CLI `--headless` et script `scripts/benchmark_autonomous.py`.
  - **Polissage anti-ping-pong (`ReflexAgent`, `MinimaxAgent`, `AlphaBetaAgent`)** :
    - Distances exactes en labyrinthe (BFS avec cache paresseux dans `Maze.shortest_distance` et `Maze.nearest_target_distance`, gérant murs et warp tunnels) au lieu de Manhattan.
    - Poids recalibrés dans `config.py` (`AI_FOOD_REMAINING_PENALTY = 100.0`, `AI_NEAREST_FOOD_WEIGHT = 45.0`) afin que manger une pastille isolée reste toujours strictement plus rentable que stagner à distance 1–2.
    - Courbe de pénalité continue pour les fantômes actifs (`AI_DANGER_GHOST_IMMEDIATE_PENALTY = 2500.0` à $d \le 1$, puis $600.0 \cdot (1/d - 1/7)$ pour $2 \le d \le 6$), supprimant le saut brutal à $d = 4 \leftrightarrow 5$.
    - Mémoire anti-oscillation partagée dans `PacManController` (`src/pacman/agents/base.py`) : pénalité de demi-tour immédiat (`AI_REVERSAL_PENALTY = 4.0`) et pénalité de revisite récente sans manger (`AI_REVISIT_PENALTY = 8.0` par visite sur une fenêtre glissante de `AI_RECENT_TILE_WINDOW = 12` tuiles, réinitialisée à chaque pastille/énergiseur mangé ou réapparition).

---

## 4. Tableau de Synthèse des Constantes Clés

| Paramètre | Valeur | Règle / Source |
| :--- | :--- | :--- |
| Dimensions grille classique | $28 \times 36$ tuiles | Jeu d'arcade original |
| Pastilles / Énergiseurs | $240\text{ dots} / 4\text{ energizers}$ | Carte classique |
| Vitesse Pac-Man | $7.6\text{ tuiles/s}$ | Spécification |
| Vitesse Fantômes normale | $7.1\text{ tuiles/s}$ | Spécification |
| Vitesse Fantôme Frightened | $3.55\text{ tuiles/s}$ (50%) | Règle projet |
| Vies initiales | 3 | Règle projet |
| Sortie de maison | Blinky: 0 (dehors), Pinky: 0, Inky: 30, Clyde: 60 dots | Spécification arcade |
| Durée Frightened | $6\text{ s}$ (clignote les 2 dernières s) | Règle projet |
| Rayon d'inhibition de Clyde | 8 tuiles (distance euclidienne) | Spécification arcade |
| Look-ahead Pinky / Inky | 4 tuiles / 2 tuiles (pivot) | Spécification arcade |
| Fruit bonus | Apparaît à 70 et 170 dots, dure 9 s (+100 pts) | Règle projet |
| Pénalité de capture | -500 pts | Règle projet (utilité IA) |
| Rayon de perception par défaut | $r = 8$ tuiles (distance Manhattan) | Règle projet |
| Timeout mode autonome | 3 minutes de temps de jeu ($180\text{ s}$) | Règle projet |
| Ordre de priorité / bris d'égalité | Up, Left, Down, Right | Règle projet |
| Cadence d'affichage | 60 FPS | Spécification technique |
