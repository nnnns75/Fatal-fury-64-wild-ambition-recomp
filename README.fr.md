<div align="center">

# FatalFuryRecomp

**Fatal Fury: Wild Ambition (Garou Densetsu: Wild Ambition), reconstruit en programme natif.**<br>
Portage non officiel du jeu de combat d'arcade Hyper Neo Geo 64 de SNK (1998), construit à partir des ROMs que vous possédez.

[English](README.md) · [Guide de compilation](docs/BUILD.md) · [Avancement](#avancement) · [Crédits](#crédits-et-licences)

</div>

> [!IMPORTANT]
> FatalFuryRecomp ne contient **pas** le jeu, et n'en contiendra jamais. Il faut vos propres copies légales de deux
> ROMs d'arcade, nommées comme dans MAME : `fatfurwa.zip` (Fatal Fury: Wild Ambition) et `hng64.zip` (les
> ROMs système Hyper Neo Geo 64). Les étapes de compilation traduisent le programme du jeu **sur votre machine**.
> Ce dépôt ne contient que du code de projet et des outils libres. Ne publiez nulle part le programme compilé,
> `recomp/generated/`, `work/`, `roms/`, ni aucune ROM ni illustration du jeu : ils appartiennent à SNK (le
> `.gitignore` les exclut déjà).

## De quoi s'agit-il

Ce n'est pas un émulateur : le programme MIPS de l'arcade est traduit en C avec
[N64Recomp](https://github.com/N64Recomp/N64Recomp), puis compilé avec un modèle écrit à la main du matériel
Hyper Neo Geo 64 (vidéo, 3D, son, carte d'E/S). C'est la même méthode que [ReBuriki](https://github.com/QuietClubGames/ReBuriki)
pour Buriki One, dont ce projet dérive. C'est le projet frère des portages de Samurai Shodown 64 (`sams64`) et de Samurai Shodown 64 2 : Warriors Rage (`sams64_2`), dont il reprend le moteur.

## Avancement

**Jouable.** Le jeu démarre depuis le BIOS d'arcade, affiche l'intro et le mode
démo, accepte les pièces, arrive à la sélection des personnages et se joue en entier avec le son et la musique. Testé
sur Steam Deck (Wine dans un conteneur, et Proton via Steam), au clavier et à la manette.

| Fonctionne | Reste à faire |
|---|---|
| Extraction des ROMs (vérifiée avec les CRC de MAME), code de démarrage décodé, programme traduit en C par N64Recomp sans erreur | Personnages cachés : le moyen de les débloquer n'est pas encore trouvé, il n'y a donc pas d'option de déblocage |
| Remplacements écrits à la main des 9 fonctions du jeu et des 6 services du BIOS qui utilisent des instructions de contrôle du processeur (vérifiés par `tests/`) | Réglages d'arcade (difficulté, free play, sang...) : les adresses de la mémoire de sauvegarde de ce jeu ne sont pas cartographiées, ces entrées de menu sont inactives |
| Vidéo (couches 2D, 3D, fonds et sols des stages répartis par l'interruption raster), son et carte d'E/S, valeurs par défaut de la mémoire de sauvegarde selon la région | Jeu en ligne et « Unlock Silber » : fonctions de Buriki One, désactivées. L'installateur Windows `Setup.exe` n'est pas adapté |
| Interface renommée, quatre boutons d'attaque au clavier et à la manette | |

Seul le set `fatfurwa` (ROMs MAME `006...`, rév. A) est géré. Les autres jeux Hyper Neo Geo 64 et les autres révisions
ne le sont pas. Les constats sur le matériel de ce jeu sont dans [docs/NOTES-fatfurwa.md](docs/NOTES-fatfurwa.md).

## Compiler

Voir **[docs/BUILD.md](docs/BUILD.md)** (en anglais). En résumé : extraire vos ROMs avec
`tools/fatfurwa/unpack_roms_fatfurwa.py`, traduire avec `translate_fatfurwa.py`, compiler avec
`build_fatfurwa_linux.py` (Linux, compilation croisée d'un programme Windows, testé sous Ubuntu 22.04), puis lancer
avec Wine, Proton ou sous Windows.

## Commandes (par défaut)

Joueur 1 : flèches, `Z X C V` = A B C D, `1` start, `5` pièce. Joueur 2 : `R F D G`, `A S Q W`, `2`, `6`.
`Échap` / `Tab` : menu (manette : Vue + Menu ensemble, soit Back + Start), `F11` plein écran, `F9` graphismes améliorés / d'origine, `F2` menu
Test de la borne, `9` Service. Les manettes de type Xbox fonctionnent : les 4 boutons d'attaque A B C D (coup faible / moyen / fort, pied) sont reconfigurables un par un dans le menu (Contrôles), avec trois dispositions prêtes à l'emploi (X Y B A, A B X Y, X Y RB RT).

## Steam Deck

Ajoutez `build/fatalfuryrecomp.exe` comme jeu non-Steam, forcez une version de Proton, mettez les options de lancement
`%command% --roms /chemin/complet/vers/roms --scale 2` et choisissez le modèle de manette **Gamepad**. Avec le modèle
« clavier et souris » du bureau, Steam transforme la manette en touches et seule la croix directionnelle répond.
Voir [docs/BUILD.md](docs/BUILD.md).

## Comment le portage a été fait

Pour porter un autre jeu de la même façon : **[docs/PORTING_GUIDE.fr.md](docs/PORTING_GUIDE.fr.md)** (pas à pas).

[docs/BOOT_PLAN_fatfurwa.md](docs/BOOT_PLAN_fatfurwa.md) décrit la carte mémoire décodée depuis le code de démarrage de
la ROM, chaque problème rencontré et sa correction. [docs/NOTES-first-game-samurai-shodown-64.md](docs/NOTES-first-game-samurai-shodown-64.md)
garde les leçons du premier jeu, et [docs/PORTING_MAP.md](docs/PORTING_MAP.md) liste ce qui est propre à Buriki One dans ReBuriki.

## Crédits et licences

- [ReBuriki](https://github.com/QuietClubGames/ReBuriki) de QuietClubGames (MIT) : le runtime, l'interface et la
  chaîne de compilation que ce projet adapte.
- [MAME](https://www.mamedev.org/) (pilote `hng64` et câblage du firmware de la carte d'E/S) : parties LGPL-2.1+ /
  BSD-3-Clause portées dans le runtime, voir [LICENSE.md](LICENSE.md) et `licenses/`.
- [N64Recomp](https://github.com/N64Recomp/N64Recomp) (MIT) traduit le code MIPS.
- ReLayer (MIT) : éléments d'interface utilisés par ReBuriki.

Projet non officiel, sans lien avec SNK. Samurai Shodown, Samurai Spirits et Hyper Neo Geo 64 appartiennent à leurs propriétaires.
