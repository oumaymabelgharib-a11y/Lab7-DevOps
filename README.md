# Lab 7 — Qualité d’une application Java avec SonarQube

[![SonarQube Analysis](https://github.com/oumaymabelgharib-a11y/Lab7-DevOps/actions/workflows/sonarqube.yml/badge.svg)](https://github.com/oumaymabelgharib-a11y/Lab7-DevOps/actions/workflows/sonarqube.yml)

Ce projet compare trois versions de [App.java](src/main/java/com/example/App.java). Maven compile le code pour Java 17, JUnit 5 vérifie le comportement, JaCoCo mesure le code exécuté et SonarQube analyse le projet `mon-app-qualite`.

## Résultats des premières analyses

| Version | Tests réussis | Lignes JaCoCo | Couverture SonarQube | Quality Gate |
| --- | ---: | ---: | ---: | --- |
| [Initiale · 06a5719](https://github.com/oumaymabelgharib-a11y/Lab7-DevOps/actions/runs/50522581027) | 1 | 1/8 | 10 % | OK |
| [Défauts volontaires · e01c0ec](https://github.com/oumaymabelgharib-a11y/Lab7-DevOps/actions/runs/50522671778) | 1 | 1/17 | 5,9 % | OK |
| [Correction · 62f398c](https://github.com/oumaymabelgharib-a11y/Lab7-DevOps/actions/runs/50522938257) | 4 | 8/8 | 100 % | OK |

La couverture SonarQube prend aussi en compte les conditions. La première version comportait deux résultats de condition non exécutés, d’où une différence avec le pourcentage des seules lignes JaCoCo.

La [version pédagogique](https://github.com/oumaymabelgharib-a11y/Lab7-DevOps/blob/e01c0ec/src/main/java/com/example/App.java) ajoute une division par zéro, une chaîne fictive utilisée comme mot de passe et des variables inutilisées. Le test initial ne vérifie que la salutation. Il reste vert même si la division échouerait à l’exécution. Les premières analyses sur des serveurs indépendants ont renvoyé zéro problème dans les rapports, y compris pour cette version. Le statut OK ne suffit donc pas à prouver l’absence de défauts.

La correction supprime la valeur fictive et le code inutile. La méthode `divide` refuse un diviseur nul avant le calcul. Les [quatre tests](src/test/java/com/example/AppTest.java) vérifient la salutation, les quotients positifs et négatifs, le refus du zéro et l’ordre des deux messages. Les deux branches du contrôle du diviseur sont couvertes.

## Reproduire en local

Prérequis : JDK 17 ou supérieur, Maven, Docker Compose et Python 3. Utiliser un port 9000 libre et une instance dédiée à ce projet. Depuis la racine du dépôt, sous PowerShell, exécuter les commandes suivantes.

```powershell
mvn clean verify
docker compose up -d
docker compose ps
python analyze.py
```

Le [script](analyze.py) attend que SonarQube soit prêt, initialise le compte administrateur de la nouvelle instance, crée le projet et génère un jeton limité au projet. Il utilise SonarScanner pour Maven avec les paramètres de `pom.xml`. Le fichier `sonar-project.properties` reprend les chemins pour le scanner CLI.

Le [tableau de bord local](http://127.0.0.1:9000/dashboard?id=mon-app-qualite) est accessible pendant que le conteneur tourne. Le fichier local `.local-sonar.json` contient le mot de passe du compte admin et le jeton en clair. Le garder privé avec les volumes correspondants. Il est exclu de Git. Arrêter le service avec `docker compose stop` pour conserver les données.

## Lire les résultats de la CI

Le [workflow](.github/workflows/sonarqube.yml) analyse les push sur `main` et `develop` ainsi que les Pull Requests vers `main`. Chaque machine GitHub lance son propre serveur sur son interface locale. Elle ne se connecte pas au PC de développement. Le scanner reçoit un `SONAR_TOKEN` temporaire et masqué. Un secret GitHub permanent ne serait pas valable sur ces serveurs renouvelés à chaque exécution.

Sur un push, le workflow rejoue les deux versions historiques sur le même serveur avant de restaurer et d’analyser le code courant. Seul le Quality Gate de la version courante est bloquant. Sur une Pull Request, seule la version proposée est analysée.

Dans **Actions → SonarQube Analysis**, ouvrir une exécution pour lire son résumé et télécharger `quality-report`. Il regroupe les mesures JSON, les rapports de tests et le rapport HTML JaCoCo. Les volumes du serveur temporaire sont supprimés en fin de job.

## Comparaison avec un profil Java dédié

La [comparaison avec le profil par défaut](https://github.com/oumaymabelgharib-a11y/Lab7-DevOps/actions/runs/50673319323) a confirmé que le profil Java actif était `Sonar way core`. Pour rendre les défauts de maintenance visibles, le script crée une copie nommée `Lab7 Java` et l’associe uniquement au projet du lab. Le profil détermine les règles exécutées. Le Quality Gate décide si les mesures satisfont les conditions de validation.

Lors de [l’analyse avec ce profil](https://github.com/oumaymabelgharib-a11y/Lab7-DevOps/actions/runs/50673651894), la version initiale a produit trois problèmes de maintenabilité liés aux sorties console (`java:S106`) et à une variable inutilisée (`java:S1481`). La version corrigée a obtenu un statut OK avec 100 % de couverture et aucun problème signalé.

L’instance a refusé l’activation de `java:S3518` avec une réponse HTTP 404. La vérification du diviseur repose donc aussi sur le test `rejectsZeroBeforeComputing`. Les mesures ne permettent pas de conclure que SonarQube reconnaît systématiquement les mots de passe fictifs ou les divisions par zéro. Consulter les rapports par version pour distinguer les défauts introduits de ceux effectivement détectés.

## Vérifications complémentaires

- `python verify_lab.py` extrait le fichier Java du commit pédagogique dans un dossier temporaire. Il reproduit l’exception arithmétique et vérifie que la chaîne fictive présente dans cet exemple a disparu du code actuel. Ce contrôle ciblé complète les règles Java de SonarQube.
- `mvn clean verify` teste notamment le refus explicite du diviseur nul avant le calcul. Le rapport HTML se trouve dans `target/site/jacoco/index.html`.
- Le contrôle GitHub obligatoire `sonarqube` applique le Quality Gate et les seuils du lab à la version courante. La couverture doit dépasser 80 %, la duplication rester sous 3 % et aucun bug ni aucune vulnérabilité de sévérité critique ou bloquante ne doit subsister. Les deux versions historiques servent à la comparaison.
- La branche `main` exige une branche à jour et un contrôle réussi, y compris pour les administrateurs. Pour proposer une modification, créer une branche puis ouvrir une Pull Request.
