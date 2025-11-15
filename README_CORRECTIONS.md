# (Projet Scrapy)

## Principales corrections
- **`itemps.py` renommé en `items.py`** (bug de nommage). `tags` conserve désormais une **liste** (plus de `TakeFirst`).
- Spiders modernisés avec **ItemLoader**, `quote_url` cohérent, déduplication des liens auteurs, champs `text_length`/`tags_count` calculés.
- **Pipelines** compatibles **QuoteItem & AuthorItem** (plus de drop des `AuthorItem`). Détection de doublons sur `quote_hash` *ou* `author_hash`.
- **Settings** robustifiés : création auto des dossiers `logs` et `data/exports`, en-têtes par défaut, middlewares simplifiés (fake UA facultatif).
- **run_spiders.py** lance `quotes_premium`, `authors`, `advanced_quotes` et journalise dans `logs/SPIDER_TIMESTAMP.log`.
- **utils.export_statistics** appelé à la fermeture de `quotes_premium`.

## Lancer
```bash
cd /chemin/vers/le/projet
python3 run_spiders.py
# ou
scrapy crawl quotes_premium
scrapy crawl authors
scrapy crawl advanced_quotes
```

## Dépendances
```bash
pip install scrapy
# (optionnel) pip install scrapy-fake-useragent
```
