# Vérifier la configuration Android et le chargement WebView

Base de comparaison sur `main` au commit `1be8b649570548ed0f2882e9c7f7936c0a69c55b`. Le 26 décembre 2026, capacité `android-source-qa`, `mobile-webview-qa` vérifiée sur Agent Toolkit 0.11.1 au commit `523e0e49f1f8b31658f267d4bbf9733318e4a02c`. Contrôle local facultatif avec Git et un clone privé autorisé. Aucun accès privé requis dans la CI publique.

## Reproduire depuis la racine

```powershell
$env:AGENT_TOOLKIT_DIR = 'D:\chemin\agent-toolkit'
python -B tools/qa.py
python -B -m unittest discover -s tests -q
node tests/save-migration.test.js
python -B tools/check_toolkit.py
```

Windows, Python 3.11.1, Node 24.22.3. Les objets Git épinglés sont chargés en mémoire. La version 4.0.0 (133) passe la QA locale, les deux tests Python historiques et le contrôle de migration de sauvegarde. Les deux tests complémentaires vérifient les verdicts communs.

- Gradle et manifeste valides, puis douze suppressions de marqueurs en mémoire, dont les options de facturation et de test.
- Les douze scripts de `JS_ORDER` passent l’ordre, la syntaxe Node, le zoom et les contrôles de références littérales SVG et OGG. Inversion des premiers scripts, zoom bloqué et marqueur manquant refusés sur des fichiers temporaires.

Les ressources déclarées dans les six autres fichiers JavaScript, les contrôles de boutique, de progression et de variantes restent du ressort de la QA historique. Les contrôles sont textuels. Aucun achat ou test sur appareil. Les APK et bundles du workflow servent uniquement à vérifier la compilation. Pour revenir au fonctionnement historique, omettre la dernière commande.

## Maintenance

Le profil reste dans ce dépôt. Aucun changement de l’outil générique. Conserver les deux commandes, vérifier le catalogue, les tests et les écarts avant un changement de SHA. Aucune synchronisation automatique. La réversion de la PR retire uniquement le contrôle optionnel et sa documentation.
