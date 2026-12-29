================================================================
  PROJET WALY — BASE DE DONNÉES FOOTBALL
  5 Grands Championnats | Saisons 2010/11 → 2025/26
================================================================

CONTENU DU PROJET
-----------------
  football_5_leagues.sql     → Dump MySQL complet (BDD + données)
  football_presentation.pptx → Présentation PowerPoint (9 slides)
  README.txt                 → Ce fichier

STRUCTURE DE LA BASE DE DONNÉES
---------------------------------
  9 tables :
    • leagues        — 5 championnats (La Liga, PL, Serie A, Bundesliga, Ligue 1)
    • seasons        — 16 saisons (2010/11 → 2025/26)
    • stadiums       — 92 stades
    • coaches        — 62 entraîneurs
    • teams          — 100 équipes
    • players        — 90 joueurs emblématiques
    • team_saison    — Participation équipe × saison × ligue (stats, points, rang)
    • player_saison  — Stats joueur par saison (buts, passes, cartons)
    • transfers      — Top 10 transferts par saison (montants réels)

  3 vues SQL prêtes à l'emploi :
    • v_top_transferts_par_saison
    • v_classement_par_saison
    • v_stats_joueurs_saison

IMPORT MYSQL
------------
  Option 1 — Ligne de commande :
    mysql -u root -p < football_5_leagues.sql

  Option 2 — Créer la BDD d'abord :
    mysql -u root -p
    > CREATE DATABASE projet_waly CHARACTER SET utf8mb4;
    > USE projet_waly;
    > SOURCE /chemin/vers/football_5_leagues.sql;

  Option 3 — phpMyAdmin :
    Onglet "Importer" → choisir football_5_leagues.sql → Exécuter

REQUÊTES EXEMPLES
-----------------
  -- Classement La Liga 2021/22
  SELECT * FROM v_classement_par_saison
  WHERE championnat = 'La Liga' AND year_start = 2021
  ORDER BY classement;

  -- Top 10 transferts saison 2022/23
  SELECT * FROM v_top_transferts_par_saison
  WHERE year_start = 2022 AND rang_saison <= 10
  ORDER BY rang_saison;

  -- Meilleurs buteurs Premier League 2018/19
  SELECT * FROM v_stats_joueurs_saison
  WHERE championnat = 'Premier League' AND year_start = 2018
  ORDER BY goals DESC LIMIT 10;

  -- Historique d'un joueur
  SELECT * FROM v_top_transferts_par_saison
  WHERE joueur = 'Kylian Mbappé'
  ORDER BY year_start;

PRÉREQUIS
---------
  • MySQL 8.0 ou supérieur
  • Encodage : utf8mb4

AUTEUR
------
  Projet Waly — 2026
================================================================
