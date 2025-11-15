import hashlib
from datetime import datetime
from scrapy.exceptions import DropItem
import logging

class DataCleaningPipeline:
    """Nettoyage et *routing* basique selon le type d'item (QuoteItem vs AuthorItem)."""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def process_item(self, item, spider):
        # Quote items (fields: text, author)
        if 'text' in item or 'author' in item:
            # Only enforce required fields for quotes
            required_fields = ['text', 'author']
            for field in required_fields:
                if not item.get(field):
                    raise DropItem(f"Missing required field: {field}")

            # light text cleanup (quote)
            if item.get('text'):
                item['text'] = self.clean_quote_text(item['text'])

            # normalize author (Title Case while preserving common edge cases)
            if item.get('author'):
                item['author'] = self.format_author_name(item['author'])

            # computed
            item['scraped_at'] = datetime.now().isoformat()
            item['quote_hash'] = self.generate_hash(item.get('text', ''), item.get('author', ''))

            self.logger.info(f" Processed quote by {item.get('author', 'Unknown')}")
            return item

        # Author items (fields: name, ...)
        if 'name' in item:
            item['scraped_at'] = datetime.now().isoformat()
            item['author_hash'] = self.generate_hash(item.get('name', ''), item.get('birth_date', ''))
            return item

        # Unknown structure: let it pass but warn
        self.logger.warning("Item structure not recognized; passing through.")
        return item

    def clean_quote_text(self, text):
        if text:
            text = text.replace('\\', '').strip('“”"\'').strip()
            return ' '.join(text.split())
        return text

    def format_author_name(self, author):
        if not author:
            return author
        # Title-case but keep dots/initials block untouched
        parts = [p if '.' in p else p.title() for p in author.split()]
        return ' '.join(parts)

    def generate_hash(self, a, b):
        unique_string = f"{a}_{b}".encode('utf-8')
        return hashlib.md5(unique_string).hexdigest()

class ValidationPipeline:
    """Validation qualité"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def process_item(self, item, spider):
        # Quote validations
        if item.get('text') and len(item['text']) < 10:
            raise DropItem("Quote text too short")
        if item.get('author') and len(item['author']) < 2:
            raise DropItem("Author name too short")

        # Tags sanity
        if item.get('tags') and isinstance(item['tags'], list) and len(item['tags']) > 20:
            item['tags'] = item['tags'][:20]

        return item

class DuplicatesPipeline:
    """Détection des doublons (basée sur quote_hash ou author_hash)"""

    def __init__(self):
        self.ids_seen = set()

    def process_item(self, item, spider):
        dupe_key = item.get('quote_hash') or item.get('author_hash')
        if dupe_key:
            if dupe_key in self.ids_seen:
                raise DropItem(f"Duplicate item found: {dupe_key}")
            self.ids_seen.add(dupe_key)
        return item

class MongoDBPipeline:
    """Pipeline placeholder pour MongoDB."""

    def open_spider(self, spider):
        pass

    def close_spider(self, spider):
        pass

    def process_item(self, item, spider):
        return item
