# πClideaN — Mode d’emploi

Version 1.5.1

Captures réelles de la Force, interface « façade » 1.5.1. [Mode d’emploi PDF](manuals/1.5.1/piClideaN-1.5.1-Mode-emploi-FR.pdf) · [English manual](USER-MANUAL.md).

## 1. Principe

πClideaN est un instrument MIDI : il ne produit aucun son. Il pilote un synthétiseur, un instrument de batterie ou une piste de samples via sa sortie MIDI dédiée.

C'est un séquenceur hybride qui associe génération euclidienne, édition pas à pas, accents, roulements, réglages par pas, randomisation sélective et probabilités.
Mais également l’autorotation, les différents sens de lecture, et la modulation par LFO, permettent de faire évoluer les motifs et leurs déclenchements.

Ses seize lignes possèdent chacune une longueur de motif, une division rythmique et un groove indépendants.
Elles peuvent ainsi boucler sur des durées différentes tout en restant synchronisées au tempo, créant des polymètres et des décalages rythmiques évolutifs.

Six onglets : BANK, PATTERN, MOD, 01 - 08, 09 - 16 et CONFIG.

Les pads **A01–A16** sélectionnent une ligne. La ligne choisie est rappelée par le gros pad à gauche de PATTERN et par le titre LANE.

## BANK

![BANK](images/1.5.1/bank.png)

Un preset contient une banque de douze **motifs A–L**. Chaque motif mémorise l’état complet des seize lignes.

À l’arrêt, touche une lettre pour rappeler le motif. En lecture, il attend la fin du motif courant et son voyant clignote en orange. Les petits boutons **>** chaînent les motifs voisins.

**LENGTH** et **STEP RATE** donnent la longueur et la division de référence aux seize lignes.

**SWING** et **FILL RATE** sont les réglages du motif : tourner le potard donne la même valeur aux seize lignes. **MIXED** signale que des lignes ont reçu leur propre valeur sur leur page (voir 01 - 08 / 09 - 16). C’est la dernière valeur touchée qui compte.

**MASTER** atténue les vélocités MIDI de 100 % à 0 %. **COPY PATTERN**, **PASTE PATTERN** et **CLEAR PATTERN** copient, collent ou effacent un motif.

**IMPORT KIT** ouvre la collection Patternarium.

![IMPORT KIT](images/1.5.1/import.png)

## 2. Connecter une cible

Choisis les sons que tu veux jouer. πClideaN apporte le rythme.

Charge πClideaN sur une piste plugin, puis charge l’instrument à jouer sur une autre piste : synthétiseur, instrument de batterie ou piste Drum.

Sur cette cible, sélectionne l’entrée MIDI :

`piClideaN MPC Out`

Reçois le **canal 1** ou tous les canaux. Chaque instance possède son port ; les suivants sont numérotés.

Ouvre CONFIG et associe chaque **MIDI NOTE** à une hauteur ou au son voulu.

Pour jouer des notes mélodiques, choisis une **SCALE** et une note **START**, puis **APPLY**. Pour un kit de batterie, adapte les notes à ses pads.

Les notes initiales sont **36–51**. Toute la sortie utilise le canal 1.

Lance le transport de l’hôte. πClideaN suit son tempo, sa position et ses boucles.

Utilise des notes distinctes pour les sons indépendants et évite de recevoir deux fois la même sortie.

## 3. PATTERN — construire une ligne

![PATTERN](images/1.5.1/trig.png)

Touche un pad **A01–A16**. Le haut de la page règle toute la ligne, la grille montre ses 32 pas.

### Dessiner le rythme

La rangée STEPS construit le motif :

**LENGTH** choisit sa longueur : 1–32 pas.

**HITS** répartit 0–LENGTH frappes sur cette longueur.

**ROTATE** déplace le motif généré autour de son cycle.

**DIVISION** donne la durée de chaque pas : 1/32, 1/16T, 1/16, 1/8T, 1/8, 1/4 ou 1/2 note (T = triolet).

Essaie des longueurs et divisions différentes entre les lignes pour entendre leurs cycles se croiser et se décaler.

Les déclenchements manuels prennent la priorité sur le motif généré. Les données hors de la longueur courante restent mémorisées.

### Donner de l’expression

La rangée LANE façonne le jeu de la ligne :

**VELOCITY** règle la force des frappes : 1–127.

**PROBABILITY** laisse une chance aux silences : 0–100 % de probabilité de jouer, roulement compris.

**HUMANIZE** fait varier la vélocité jusqu’à l’écart choisi : 0–50, une fois par pas.

**GATE** règle la tenue des notes : 10–95 % du pas. Il agit en mode GATE ; voir CONFIG pour HOLD.

### Jouer avec la ligne

**MUTE** coupe la ligne.

**SOLO** permet d’écouter une ou plusieurs lignes ensemble. Mute reste prioritaire.

**PLAYHEAD** et **AUTO ROT** de la ligne sont aussi sur cette page (détails dans 01 - 08 / 09 - 16).

## 4. TRIG, ACCENT, FILL, SELECT — travailler un pas

![ACCENT](images/1.5.1/accent.png)

Les quatre outils sous les potards décident de ce que fait un appui sur un pas.

**TRIG** ajoute ou retire une frappe.

**ACCENT** pose ou retire un accent : la frappe joue à la vélocité 127 et une **barre claire** apparaît en haut du pas. Sur un pas vide, la frappe est créée avec son accent.

**FILL** pose ou retire un roulement, montré par **deux points**. Le pas rejoue sa note plusieurs fois, au **FILL RATE** de la ligne (de 2 à 8 coups par pas), de plus en plus faibles. Sur un pas vide, la frappe est créée. Un roulement ne joue que sur un pas qui a une frappe.

**SELECT** choisit un pas sans le modifier. Son cadre devient orange et le haut de l’écran lui appartient :

![SELECT](images/1.5.1/select.png)

**STEP** choisit le pas (Q1).

**VELOCITY** remplace sa vélocité de ligne : 1–127.

**PROBABILITY** remplace sa probabilité de ligne : 0–100 %. Les deux probabilités ne sont pas multipliées.

**GATE** fixe sa durée : 10–95 % du pas. HOLD garde la priorité.

Un réglage propre au pas allume un **point orange** sur son potard et en bas à droite du pas. Un accent ne compte pas comme réglage : il se voit déjà par sa barre.

**CLEAR STEP** efface les réglages du pas et garde la frappe, l’accent et le roulement.

Les modifications sont immédiates, sans annulation.

## 5. RAND, VAR et RDM 8

### RAND sélectif

Garde ce qui te plaît. Laisse le hasard explorer le reste.

Un premier appui sur **RAND** ouvre la sélection. Le bouton passe au vert.

Touche les potards à faire varier. Ils passent au **vert** ; leurs valeurs restent inchangées pour le moment.

Un second appui sur **RAND** applique le tirage. Seuls les paramètres sélectionnés changent, puis la sélection se ferme.

Les huit potards de la ligne sont disponibles. Sans sélection, rien ne change. Changer de ligne ou d’outil annule la sélection. Les Q-Links sont en pause pendant celle-ci.

Un nouveau LENGTH respecte HITS et ROTATE non sélectionnés. Si RAND change LENGTH, HITS ou ROTATE, les déclenchements manuels sont effacés ; accents, roulements et réglages de pas restent à leur numéro de pas.

Un tirage peut redonner la même valeur.

RAND, ALTER et RDM 8 limitent les pas actifs générés à **75 % de la longueur de chaque ligne**, arrondis vers le bas (12/16, 24/32). L’édition manuelle reste libre. Si le plafond est impossible à respecter, la ligne reste intacte et la sélection se ferme. Une ligne générée d’un seul pas est silencieuse.

### ALTER et A/B — faire évoluer une ligne

![VARIATIONS](images/1.5.1/pc-variations.png)

*Aperçu PC du panneau.*

Touche **VAR** pour ouvrir VARIATIONS.

Choisis **LENGTH, HITS, ROTATE et/ou DIVISION**, puis **LIGHT, MEDIUM ou FREE** pour doser les changements. Touche **ALTER** : une recherche guidée compare la proximité du motif, ses appuis, sa densité et ses respirations.

**VERSION A / B**, sur la page comme dans le panneau, choisit l’une des deux versions rythmiques de la ligne sélectionnée. Au premier usage, elles sont identiques. Tes modifications appartiennent à la version choisie.

**COPY A > B** remplace B par A et sélectionne B. Une façon simple de préparer une copie de départ.

Depuis **A**, **ALTER** garde A et prépare son résultat dans B. Depuis **B**, un nouvel ALTER développe B en conservant A. **CLOSE** revient à PATTERN en gardant la version sélectionnée active.

**LIGHT** reste proche du motif de départ. **MEDIUM** autorise davantage de changement. **FREE** explore plus largement, en respectant les paramètres protégés et la densité maximale. Ce n’est pas une remise à zéro sans contraintes.

Le passage A/B est immédiat : il n’attend pas la mesure suivante. Les notes tenues par cette ligne sont relâchées.

A/B conserve rythme, accents, roulements et réglages par pas. Notes, paramètres de ligne, MUTE/SOLO, HOLD, parcours et MOD restent communs. Une variation incompatible avec les protections ou la densité laisse la ligne intacte.

### RDM 8 — construire huit motifs ensemble

Touche **RDM 8**, puis **APPLY**. **CANCEL** ne change rien.

Les lignes **01–08** sont générées ensemble : appuis, réponses et espaces sont recherchés sur une grille temporelle commune. Les lignes **09–16 restent intactes**.

Sur 01–08, les personnalisations et variantes A/B sont effacées ; Velocity et Probability reviennent à 100, Humanize à 0 et Gate à 50. HOLD, Solo, parcours et auto-rotation sont réinitialisés ; les emplacements MOD affectés à ces huit lignes repassent sur NONE/OFF.

Un SOLO conservé sur 09–16 peut rendre les nouvelles lignes 01–08 inaudibles.

Les **MUTE**, les **hauteurs MIDI** et la **gamme appliquée** restent conservés. Le calcul se fait en arrière-plan ; un changement de contexte pendant la recherche peut annuler sa proposition.

Pour démarrer : génère huit lignes avec RDM 8, garde les lignes indésirables mutées, puis développe une ligne à la fois avec VAR.

## 6. MOD — deux LFO par emplacement

![MOD](images/1.5.1/mod.png)

Ajoute du mouvement à une ligne, ou laisse une forme d’onde créer ses propres déclenchements.

Choisis **MOD 1–MOD 4**, puis affecte une ligne avec **LANE**.

Chaque ligne peut utiliser un emplacement. Par défaut, tous les emplacements sont sur **NONE** et les LFO sur **OFF**. Un point orange sur un pad de ligne signale une ligne modulée.

La sélection MOD ne change pas la ligne choisie dans PATTERN.

### Construire le mouvement

Passe le LFO sur **ON**, puis choisis sa forme :

Sine, Triangle, Ramp Up, Ramp Down, Square, Sample & Hold, Random Smooth, Free Curve, Random Walk, Random Loop ou Bounce.

**SQUARE** règle la largeur d’impulsion. **RANDOM WALK** ajuste la taille des déplacements aléatoires. **RANDOM LOOP** règle la longueur et l’évolution de la boucle. **BOUNCE** règle la gravité et le rebond.

**SYNC** cale son cycle sur le tempo : de 1/16 de note à 4 mesures.

Sans SYNC, règle sa fréquence indépendamment : 0,05–20 Hz.

**DEPTH** dose la modulation : −100 à +100. Les valeurs négatives l’inversent.

**OFFSET** décale son niveau. **PHASE** décale sa position dans le cycle : 0–359°.

En **FREE CURVE**, dessine ta propre forme avec huit sliders.

Choisis une **DESTINATION** :

NONE, Velocity, Probability, Humanize, Gate, **Fill Rate** ou Note On.

**FILL RATE** fait varier la vitesse des roulements de la ligne, entre 2 et 8 coups par pas.

La modulation des paramètres agit sur la lecture. Les valeurs enregistrées dans tes lignes et tes pas restent intactes.

### Chaîner les deux LFO

Choisis **LFO 2 RATE, DEPTH ou OFFSET** comme destination du LFO 1, ou l’inverse pour le LFO 2.

Une forme fait alors évoluer l’autre : par exemple, Random Walk fait varier la profondeur d’un LFO qui déclenche des notes.

Les réglages enregistrés restent intacts. Si les deux LFO se modulent mutuellement, le calcul utilise la valeur précédente et reste borné.

### Mélanger les deux formes

Tourne **MIX** vers la source à privilégier dans la modulation :

- −100 : LFO 1 seul.
- 0 : mélange égal.
- +100 : LFO 2 seul.

Chaque LFO garde sa destination. Une source activée sur NONE peut toujours alimenter le mélange.

### Laisser le LFO lancer les notes

Choisis **NOTE ON**, puis règle le seuil en glissant sur le graphe :

Un franchissement montant du seuil lance une note.

Un franchissement descendant la relâche.

Pendant cette tenue, les déclenchements des pas sur la même note/canal sont suspendus.

Le séquenceur continue d’avancer, puis reprend au prochain déclenchement normal après relâchement.

### Lire les courbes

Les aperçus montrent **quatre mesures** au tempo courant.

Les formes aléatoires montrent un exemple, pas la prochaine suite jouée.

OFF et les lignes inaudibles suspendent la phase. La reprise conserve cette phase sans lancer immédiatement une note déjà au-dessus du seuil.

Réaffecter une ligne libère sa précédente note LFO.

## 7. Repères visuels

Suis le rythme en regardant **A01–A16** : un pad s’éclaire lorsqu’une note de sa ligne part. Lignes mutées, exclues du solo, silences et frappes rejetées par probabilité ne s’éclairent pas. Ce retour représente l’activité MIDI, pas une mesure du son.

Les pads des lignes mutées sont pâles. Les sélectionner ne les démute pas.

**Pas coloré :** frappe, dans la couleur de sa ligne.

**Barre claire en haut du pas :** accent.

**Deux points :** roulement FILL.

**Point orange en bas à droite :** réglage propre au pas.

**Cadre sombre :** tête de lecture.

**Cadre orange :** pas choisi en SELECT.

**Bouton bleu :** mode ou état actif. **Vert :** sélection RAND, AUTO ROT, APPLY en attente.

## 8. 01 - 08 / 09 - 16 — lecture, rotation et groove

![01–08](images/1.5.1/lignes-autorot.png)

Prends du recul et regarde huit lignes jouer ensemble, avec leurs accents et leurs roulements.

Touche un pad pour travailler la ligne avec les commandes de droite. **M** et **S** agissent sur leur propre rangée.

### Changer de direction

Touche **PLAYHEAD** pour ouvrir le panneau des parcours. Choisis un mode : il s’applique et le panneau se ferme. **CLOSE** conserve le mode courant.

**FWD / REV :** avance ou recule.

**PEND1 :** fait l’aller-retour en répétant les extrémités : 1–2–3–4–4–3–2–1.

**PEND2 :** repart sans répéter les extrémités : 1–2–3–4–3–2.

**URN :** visite chaque pas une fois, dans un ordre mélangé à chaque cycle.

### Faire tourner le motif

Active **AUTO ROT**.

**SHIFT** choisit le déplacement : −8 à +8 pas. Une valeur négative tourne dans l’autre sens.

**EVERY** choisit l’intervalle : 1–16 cycles de ligne. Par exemple, SHIFT 1 et EVERY 2 déplacent le motif d’un pas tous les deux cycles complets de la ligne.

Le cycle dépend du parcours, pas nécessairement d’une mesure hôte. Accents, roulements et réglages de pas suivent leur frappe.

**SHIFTED** et **CYCLE** affichent la rotation cumulée et le cycle courant. **RESET PHASE** demande une remise en phase à la prochaine frontière de pas en lecture.

### Donner son groove à la ligne

Le bloc **GROOVE** règle la ligne choisie :

**SWING** : 0–100 %. Les pas impairs sont retardés.

**FILL RATE** : 2.00 x à 8.00 x, la vitesse des roulements de cette ligne.

C’est la dernière valeur touchée qui compte : un réglage sur BANK remet toutes les lignes à la même valeur, et BANK affiche **MIXED** tant que les lignes diffèrent.

## 9. CONFIG — notes MIDI et GATE / HOLD

![CONFIG](images/1.5.1/config.png)

Associe un son à chaque ligne, puis choisis la tenue de ses notes.

**MIDI NOTE** règle la note émise : 0–127, avec son nom selon la convention Force, par exemple **36 · C1**.

La vue générale utilise **DRUM**, avec les notes 36–51. Touche **GATE / HOLD** à côté d’une ligne pour changer sa tenue. La capture montre HOLD sur A01, A02 et A05 ; les autres lignes utilisent GATE.

### Jouer une gamme

![SCALE](images/1.5.1/config-gamme.png)

La liste **SCALE** ouvre le panneau des gammes. Choisis **DRUM**, une gamme ou un mode.

**START** choisit la note de départ complète : tonique et octave.

Le champ modifié devient vert, ainsi que **APPLY**. Les hauteurs ne changent pas avant APPLY.

Ici, **Dorian mode** est préparé à partir de **36 · C1**, mais les seize notes affichent encore l’affectation DRUM. APPLY répartirait les notes de la gamme dans l’ordre ascendant ; choisir une gamme seul ne modifie pas le jeu.

**RESET** rétablit DRUM, notes 36–51, sans modifier les rythmes, les accents, les roulements, les réglages de pas ni GATE/HOLD.

Si les seize notes dépassent la plage MIDI, baisse START avant d’appliquer.

### Des frappes courtes : GATE

**GATE** utilise la durée de note réglée dans PATTERN.

À 120 BPM et en 1/16, un pas dure 125 ms. GATE 50 tient 62,5 ms. Dans un roulement, chaque frappe est raccourcie pour ne pas chevaucher la suivante.

Les retours normaux de boucle hôte préservent les cycles indépendants et les tenues. Stop ou un déplacement volontaire du transport sont des actions distinctes.

### Laisser continuer : HOLD

**HOLD** garde la note tenue jusqu’au prochain déclenchement effectif de la ligne. L’ancienne note est relâchée avant le départ de la suivante.

Silences et frappes rejetées par probabilité laissent la note continuer. Les roulements redéclenchent ; la dernière répétition reste tenue.

Le pourcentage Gate reste mémorisé mais inactif en HOLD.

Changement de mode, Stop, Mute et exclusion par Solo relâchent les notes détenues.

HOLD convient aux samples longs et instruments tenus. Il ne prolonge pas un sample terminé : la cible doit répondre à Note Off, que One Shot peut ignorer.

Utilise des notes distinctes pour des lignes indépendantes. Une même note/canal fait intervenir la protection contre les chevauchements.

### COUNT-IN — suivre le décompte de l’hôte

Règle **COUNT-IN** comme le décompte de MPC :

- **OFF** : aucune attente ajoutée.
- **RECORD** : attendre au départ de l’enregistrement.
- **RECORD + PLAY** : attendre au départ de la lecture ou de l’enregistrement.

Ce réglage n’active ni le métronome ni le décompte de MPC. Il indique à πClideaN quand retenir les notes des motifs et des LFO. Une limite de sécurité de huit temps évite une attente indéfinie si les réglages diffèrent.

## 10. Q-Links et automatisation

Prends les Q-Links pour jouer directement avec les réglages.

| Page | Q-Links |
| --- | --- |
| BANK | Length · Step Rate · Swing · Fill Rate · Master |
| PATTERN · TRIG / ACCENT / FILL | Q1–Q4 Velocity, Probability, Humanize, Gate · Q5–Q8 Length, Hits, Rotate, Division |
| PATTERN · SELECT | Q1 Step · Q2 Velocity · Q3 Probability · Q4 Gate du pas |
| MOD | Q1–Q4 Depth, Offset, Phase, Threshold du LFO 1 · Q5–Q8 les mêmes pour le LFO 2 |
| 01 - 08 / 09 - 16 | Ligne · Shift · Every · Swing · Fill Rate |

CONFIG utilise le tactile et la molette. Le contour de focus indique ce que la molette va modifier.

Pour l’automatisation hôte, utilise les paramètres propres aux lignes et aux pas. Les alias contextuels dépendent de la sélection. L’automatisation des pas vise leurs données sources, qui peuvent se déplacer par rotation.

L’automatisation hôte est distincte de l’entrée CC MIDI : le plugin n’enregistre ni ne rejoue les CC.

## 11. Presets, projets et lecture

Pars de **INIT** pour obtenir seize lignes silencieuses et les notes par défaut, puis ajoute des frappes ou utilise RDM 8.

Le menu natif **PRESET** propose aussi, après INIT, les 150 kits Patternarium de πToniC, dans le même ordre et sous les mêmes noms. Charger un preset remplace les réglages courants de l’instrument.

**IMPORT KIT** (BANK) charge les motifs A–L d’un fichier `.mtpreset` et leurs enchaînements sur les lignes 01–08, avec leurs accents, leurs roulements FILL, leur swing et leurs triolets. Une frappe importée joue à 64, un accent à 127. Les accents et roulements importés se modifient ensuite avec ACCENT et FILL.

Tu tiens un rythme qui te plaît ? Sauve ton propre preset depuis le menu natif de l’hôte, ou **sauvegarde le projet**.

L’état sauvegardé conserve les motifs A–L, les deux variantes A/B, accents, roulements, réglages par pas, groove de chaque ligne, notes MIDI, gamme appliquée, GATE/HOLD, COUNT-IN, parcours et les quatre emplacements MOD.

**Depuis la 1.5.1**, RATCHET et DECAY sont retirés, au profit des roulements FILL. Un ancien projet s’ouvre tel quel : un ratchet y rejoue comme un roulement, au FILL RATE de sa ligne, et DECAY est ignoré. Le pas est converti dès qu’on le modifie.

La 1.3.4 a introduit une extension d’état A/B, que les moteurs plus anciens ne savent pas lire : conserve les projets originaux pour pouvoir y revenir.

Les notes tenues et les phases LFO de lecture ne sont pas sauvegardées. Stop relâche les notes détenues.

πClideaN ne crée pas de clips natifs, ne pilote pas les LED des pads physiques et ne produit aucun audio.

### Préférences rythmiques

ALTER et RDM 8 utilisent des préférences compactes extraites de Groove MIDI Dataset : espacements, appuis métriques compatibles, densités et superpositions. Tout fonctionne localement sur la Force. Cet ajout ne produit pas de swing, de décalage temporel humain ni de génération harmonique. [Méthode et crédits](GROOVE-STATISTICS.md).

## Panneaux de sélection

Les sélecteurs ouvrent un panneau au-dessus de l’écran assombri. Choisis une option, ou touche CLOSE sans modifier le réglage.

![Gammes](images/1.5.1/panneau-gamme.png)

![Parcours](images/1.5.1/panneau-playhead.png)

![Destination de modulation (aperçu PC)](images/1.5.1/pc-destination.png)
