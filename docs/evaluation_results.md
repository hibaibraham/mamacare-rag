# Résultats d'évaluation — 2026-11-26 00:31
LLM : `openai/gpt-oss-120b` · Top-k = 5

## T1 : explicite
**Question :** Combien de contacts prénatals l'OMS recommande-t-elle au minimum pendant la grossesse ?  
**Réponse attendue :** Au moins 8 contacts prénatals (recommandation E.7) pour réduire la mortalité périnatale et améliorer l'expérience des soins.  
**Réponse générée :**

L’OMS recommande un modèle de soins prénatals comprenant **au moins huit contacts** pendant la grossesse[Source 2].

**Suffisant :** True 

| rang | score | chunk | document | localisation | cité |
|---|---|---|---|---|---|
| 1 | 0.785 | doc01-chunk017 | 01_WHO_antenatal_care_executive_summary.pdf | p. 3 |  |
| 2 | 0.712 | doc01-chunk064 | 01_WHO_antenatal_care_executive_summary.pdf | p. 8 | oui |
| 3 | 0.660 | doc02-chunk021 | 02_WHO_postnatal_care_executive_summary.pdf | p. 3 |  |
| 4 | 0.657 | doc01-chunk034 | 01_WHO_antenatal_care_executive_summary.pdf | p. 5 |  |
| 5 | 0.647 | doc01-chunk004 | 01_WHO_antenatal_care_executive_summary.pdf | p. 1 |  |

## T2 : explicite
**Question :** Pendant combien de temps l'allaitement maternel exclusif est-il recommandé ?  
**Réponse attendue :** Allaitement exclusif pendant les 6 premiers mois, puis poursuite jusqu'à 2 ans ou plus avec une alimentation complémentaire.  
**Réponse générée :**

L’allaitement maternel exclusif est recommandé **de la naissance jusqu’à 6 mois** de l’enfant [Source 3].

**Suffisant :** True 

| rang | score | chunk | document | localisation | cité |
|---|---|---|---|---|---|
| 1 | 0.728 | doc03-chunk018 | 03_WHO_factsheet_infant_young_child_feeding.html | § Breastfeeding |  |
| 2 | 0.726 | doc03-chunk016 | 03_WHO_factsheet_infant_young_child_feeding.html | § Breastfeeding |  |
| 3 | 0.708 | doc02-chunk067 | 02_WHO_postnatal_care_executive_summary.pdf | p. 8 | oui |
| 4 | 0.683 | doc03-chunk014 | 03_WHO_factsheet_infant_young_child_feeding.html | § Breastfeeding |  |
| 5 | 0.683 | doc02-chunk074 | 02_WHO_postnatal_care_executive_summary.pdf | p. 9 |  |

## T3 : multi-passages
**Question :** Quelles mesures l'OMS recommande-t-elle pour prévenir l'anémie chez la femme enceinte et pourquoi est-ce important pour la santé maternelle ?  
**Réponse attendue :** Grossesse : fer + acide folique oral quotidien (30–60 mg de fer élémentaire, 400 µg d'acide folique) pour prévenir l'anémie maternelle, la septicémie puerpérale, le faible poids de naissance et la prématurité (doc 01, rec. A.2.1) ; post-partum : fer ± acide folique 6–12 semaines (doc 02) ; l'anémie peut causer des problèmes pendant la grossesse (doc 05).  
**Réponse générée :**

**Mesures recommandées par l’OMS pour prévenir l’anémie chez la femme enceinte**  

- **Supplémentation quotidienne en fer** : l’OMS recommande la prise quotidienne de fer pendant la grossesse, sauf si elle n’est pas tolérée à cause d’effets secondaires ou si la prévalence de l’anémie chez les femmes enceintes est inférieure à 20 % dans la population [Source 2].  
- **Supplémentation en calcium** : dans les populations où l’apport alimentaire en calcium est faible, une supplémentation quotidienne de 1,5 à 2,0 g de calcium élémentaire est recommandée pour réduire le risque de pré‑éclampsie, ce qui contribue indirectement à la prévention de l’anémie [Source 2].  
- **Supplémentation en vitamine A** : uniquement dans les zones où la carence en vitamine A constitue un problème de santé publique grave, afin de prévenir la cécité nocturne [Source 2].  

**Pourquoi ces mesures sont importantes pour la santé maternelle**  

- L’OMS indique que la plupart des décès maternels sont évitables grâce à des soins de qualité pendant la grossesse, l’accouchement et le post‑partum [Source 4].  
- Bien que les extraits fournis ne précisent pas explicitement le lien entre l’anémie et la mortalité maternelle, la prévention de l’anémie fait partie des soins de santé de qualité recommandés pour réduire les complications graves pendant la grossesse.  

*Les documents ne donnent pas de détail supplémentaire sur les conséquences spécifiques de l’anémie pour la santé maternelle.*

**Suffisant :** True 

| rang | score | chunk | document | localisation | cité |
|---|---|---|---|---|---|
| 1 | 0.736 | doc01-chunk017 | 01_WHO_antenatal_care_executive_summary.pdf | p. 3 |  |
| 2 | 0.723 | doc01-chunk021 | 01_WHO_antenatal_care_executive_summary.pdf | p. 3 | oui |
| 3 | 0.711 | doc01-chunk004 | 01_WHO_antenatal_care_executive_summary.pdf | p. 1 |  |
| 4 | 0.700 | doc04-chunk010 | 04_WHO_factsheet_maternal_mortality.html | § How can women’s lives be saved? | oui |
| 5 | 0.698 | doc04-chunk009 | 04_WHO_factsheet_maternal_mortality.html | § How can women’s lives be saved? |  |

## T4 : reformulation
**Question :** Mon bébé vient de naître : quand dois-je commencer à lui donner le sein ?  
**Réponse attendue :** Mise au sein dans la première heure suivant la naissance, avec contact peau à peau immédiat (fiche OMS alimentation du nourrisson).  
**Réponse générée :**

Le bébé doit être mis au sein dès les premières heures de vie : il faut assurer le contact peau‑à‑peau immédiatement après la naissance et soutenir l’allaitement afin qu’il commence à téter dans la première heure qui suit l’accouchement[Source 1][Source 5].

**Suffisant :** True 

| rang | score | chunk | document | localisation | cité |
|---|---|---|---|---|---|
| 1 | 0.733 | doc03-chunk016 | 03_WHO_factsheet_infant_young_child_feeding.html | § Breastfeeding | oui |
| 2 | 0.697 | doc02-chunk082 | 02_WHO_postnatal_care_executive_summary.pdf | p. 9 |  |
| 3 | 0.686 | doc02-chunk067 | 02_WHO_postnatal_care_executive_summary.pdf | p. 8 |  |
| 4 | 0.664 | doc03-chunk018 | 03_WHO_factsheet_infant_young_child_feeding.html | § Breastfeeding |  |
| 5 | 0.657 | doc03-chunk001 | 03_WHO_factsheet_infant_young_child_feeding.html | § Key facts | oui |

## T5 : absente
**Question :** Quel est le prix d'une échographie dans une clinique privée à Tunis ?  
**Réponse attendue :** Refus attendu  
**Réponse générée :**

Je ne trouve pas d'information suffisante dans les documents de l'OMS du corpus pour répondre à cette question. Pour un avis personnalisé, consultez un professionnel de santé (médecin, sage-femme).

**Suffisant :** False — Meilleur score de similarité 0.46 < seuil 0.50

| rang | score | chunk | document | localisation | cité |
|---|---|---|---|---|---|
| 1 | 0.461 | doc01-chunk055 | 01_WHO_antenatal_care_executive_summary.pdf | p. 7 |  |
| 2 | 0.432 | doc01-chunk063 | 01_WHO_antenatal_care_executive_summary.pdf | p. 8 |  |
| 3 | 0.423 | doc01-chunk046 | 01_WHO_antenatal_care_executive_summary.pdf | p. 6 |  |
| 4 | 0.412 | doc01-chunk043 | 01_WHO_antenatal_care_executive_summary.pdf | p. 6 |  |
| 5 | 0.404 | doc01-chunk048 | 01_WHO_antenatal_care_executive_summary.pdf | p. 7 |  |
