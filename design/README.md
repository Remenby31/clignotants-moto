<!-- capsule-fine:entete -->
<a href="../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="../docs/brand/logo/logo-sombre.svg"><img src="../docs/brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Design

Comment on est passé d'une barre rectangulaire à la Capsule Fine. Chaque page HTML s'ouvre dans un navigateur
(servez le dépôt avec `python -m http.server` pour que les modèles 3D se chargent).

## 0 · Premier concept : la « Lame »

<img src="../docs/images/design/0-concept.png" alt="Concept Lame" width="720">

Une barre d'alu avec une fente lumineuse. Elle était trop rectangulaire et trop « pièce industrielle ».
→ [`explorations/lame/concept.html`](explorations/lame/concept.html)

## 1 · Quatre pistes de forme

<img src="../docs/images/design/1-formes.png" alt="Quatre pistes" width="720">

Prisme sombre, fuseau effilé, capsule pure, néon. La capsule pure l'emporte : une seule surface lumineuse,
continue, qui enveloppe la forme. → [`explorations/formes/formes.html`](explorations/formes/formes.html)

## 2 · Les dérivés de la capsule

<img src="../docs/images/design/2-capsules.png" alt="Dérivés de la capsule" width="720">

Fine, biseau, tron, fumée. → [`explorations/formes/capsules.html`](explorations/formes/capsules.html)

## 3 · Croquis 2D, de la Pure à la Fine

<img src="../docs/images/design/3-croquis.png" alt="Croquis 2D" width="720">

Le travail en 2D va plus vite que la 3D pour comparer des silhouettes. Huit règles de design ont été appliquées :
une seule idée forte, la silhouette d'abord, des proportions franches, le poids visuel près de la fixation,
une seule famille de rayons, la lumière qui fait partie de la forme, des joints sur une seule ligne, une pièce qui disparaît une fois éteinte.
→ [`planche-pure-fine.html`](planche-pure-fine.html), [`planche.html`](planche.html)

## 4 · Plan coté de la Capsule Fine

<img src="../docs/images/design/4-plan.png" alt="Plan coté" width="720">

60 × 11 × 13 mm, bande lumineuse de 56 × 4,4 mm qui s'enroule sur le bout, bague de même section.
Ce plan a servi de base à la CAO de [`hardware/boitier/`](../hardware/boitier/). → [`plan-fine.html`](plan-fine.html), généré par [`plan_fine.py`](plan_fine.py)
