"""
Items definition for Scrapy project
Defines data structures and processors for scraped data
"""
import scrapy
from itemloaders.processors import TakeFirst, MapCompose, Identity, Compose
from w3lib.html import remove_tags

def clean_text(text: str):
    """Basic text cleaning for quotes."""
    if not text:
        return None
    text = text.strip().strip('“”"\'')
    # collapse internal whitespace
    text = ' '.join(text.split())
    return text or None

def clean_author(author: str):
    """Clean and lightly normalize author names (preserve special capitalization)."""
    if not author:
        return None
    author = author.strip()
    return author or None

def process_tags(tags):
    """Normalize and deduplicate tags, returning a list."""
    if not tags:
        return []
    cleaned = [t.strip().lower() for t in tags if t and t.strip()]
    # preserve order while deduping
    seen, out = set(), []
    for t in cleaned:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out

def clean_description(description: str):
    """Normalize author descriptions."""
    if not description:
        return None
    description = ' '.join(description.strip().split())
    return description or None

class QuoteItem(scrapy.Item):
    """Quote item with validation and processing"""
    text = scrapy.Field(
        input_processor=MapCompose(remove_tags, clean_text),
        output_processor=TakeFirst()
    )
    author = scrapy.Field(
        input_processor=MapCompose(remove_tags, clean_author),
        output_processor=TakeFirst()
    )
    # keep list as list (no TakeFirst here)
    tags = scrapy.Field(
        input_processor=Compose(lambda values: process_tags(values)),
        output_processor=Identity()
    )
    # URLs and metadata
    author_url = scrapy.Field(output_processor=TakeFirst())
    quote_url = scrapy.Field(output_processor=TakeFirst())
    page_number = scrapy.Field(output_processor=TakeFirst())
    # Computed fields
    scraped_at = scrapy.Field(output_processor=TakeFirst())
    text_length = scrapy.Field(output_processor=TakeFirst())
    tags_count = scrapy.Field(output_processor=TakeFirst())
    quote_hash = scrapy.Field(output_processor=TakeFirst())
    # Optional advanced enrichment
    keywords = scrapy.Field()          # list[str]
    sentiment_score = scrapy.Field(output_processor=TakeFirst())
    language = scrapy.Field(output_processor=TakeFirst())

class AuthorItem(scrapy.Item):
    """Author item with biographical information"""
    name = scrapy.Field(
        input_processor=MapCompose(remove_tags, clean_author),
        output_processor=TakeFirst()
    )
    birth_date = scrapy.Field(
        input_processor=MapCompose(remove_tags, str.strip),
        output_processor=TakeFirst()
    )
    birth_place = scrapy.Field(
        input_processor=MapCompose(remove_tags, str.strip),
        output_processor=TakeFirst()
    )
    description = scrapy.Field(
        input_processor=MapCompose(remove_tags, clean_description),
        output_processor=TakeFirst()
    )
    author_url = scrapy.Field(output_processor=TakeFirst())
    scraped_at = scrapy.Field(output_processor=TakeFirst())
    # Additional metadata
    quote_count = scrapy.Field(output_processor=TakeFirst())
    author_hash = scrapy.Field(output_processor=TakeFirst())
