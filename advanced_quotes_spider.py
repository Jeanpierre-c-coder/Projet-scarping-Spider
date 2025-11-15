import scrapy
from scrapy.loader import ItemLoader
from projet_scrapy.items import QuoteItem
from urllib.parse import urljoin, urlparse
import re

class EnhancedQuotesSpider(scrapy.Spider):
    """
    Spider avancé pour extraire des citations avec gestion d'erreurs,
    pagination intelligente et métriques détaillées
    """
    name = "enhanced_quotes"
    allowed_domains = ["quotes.toscrape.com"]
    start_urls = ["https://quotes.toscrape.com/"]
    
    custom_settings = {
        'CLOSESPIDER_ITEMCOUNT': 500,
        'DOWNLOAD_DELAY': 0.5,
        'CONCURRENT_REQUESTS_PER_DOMAIN': 4,
    }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.pages_crawled = 0
        self.quotes_extracted = 0
        self.errors_count = 0
        
    def start_requests(self):
        """Génération des requêtes initiales"""
        for url in self.start_urls:
            yield scrapy.Request(
                url=url,
                callback=self.parse,
                errback=self.errback_handler,
                meta={'page_number': 1}
            )
    
    def parse(self, response):
        """
        Parse la page et extrait les citations
        """
        self.pages_crawled += 1
        page_num = response.meta.get('page_number', 'unknown')
        
        self.logger.info(f" Parsing page {page_num}: {response.url}")
        
        # Extraction des citations
        quotes = response.css('div.quote')
        self.logger.info(f"✨ Found {len(quotes)} quotes on page {page_num}")
        
        for quote in quotes:
            yield from self.parse_quote(quote, response)
        
        # Pagination intelligente
        next_page = self.get_next_page(response)
        if next_page:
            next_page_num = page_num + 1 if isinstance(page_num, int) else page_num
            self.logger.info(f"  Following to page {next_page_num}")
            yield response.follow(
                next_page,
                callback=self.parse,
                errback=self.errback_handler,
                meta={'page_number': next_page_num}
            )
    
    def parse_quote(self, quote_selector, response):
        """
        Extrait une citation individuelle avec ItemLoader
        """
        try:
            loader = ItemLoader(item=QuoteItem(), selector=quote_selector)
            
            # Champs principaux
            loader.add_css('text', 'span.text::text')
            loader.add_css('author', 'small.author::text')
            loader.add_css('tags', 'div.tags a.tag::text')
            
            # URL de la page
            loader.add_value('quote_url', response.url)
            loader.add_value('page_number', response.meta.get('page_number'))
            
            # URL de l'auteur
            author_link = quote_selector.css('span a::attr(href)').get()
            if author_link:
                author_url = urljoin(response.url, author_link)
                loader.add_value('author_url', author_url)
            
            item = loader.load_item()
            self.quotes_extracted += 1
            
            yield item
            
        except Exception as e:
            self.logger.error(f" Error parsing quote: {e}")
            self.errors_count += 1
    
    def get_next_page(self, response):
        """
        Détection intelligente de la page suivante
        """
        # Méthode 1: Lien "Next"
        next_link = response.css('li.next a::attr(href)').get()
        if next_link:
            return next_link
        
        # Méthode 2: Pagination numérotée
        current_page = response.meta.get('page_number', 1)
        next_page_link = response.css(f'li.page a:contains("{current_page + 1}")::attr(href)').get()
        if next_page_link:
            return next_page_link
        
        return None
    
    def errback_handler(self, failure):
        """
        Gestion centralisée des erreurs
        """
        self.errors_count += 1
        self.logger.error(f" Request failed: {failure.request.url}")
        self.logger.error(f"Error type: {failure.type}")
        
        if failure.check(scrapy.exceptions.HttpError):
            response = failure.value.response
            self.logger.error(f"HTTP Error {response.status}")
        elif failure.check(scrapy.exceptions.DNSLookupError):
            self.logger.error("DNS Lookup failed")
        elif failure.check(scrapy.exceptions.TimeoutError):
            self.logger.error("Request timeout")
    
    def closed(self, reason):
        """
        Statistiques finales du spider
        """
        self.logger.info(" SPIDER COMPLETED")
        
        self.logger.info(f" Pages crawled: {self.pages_crawled}")
        self.logger.info(f" Quotes extracted: {self.quotes_extracted}")
        self.logger.info(f" Errors encountered: {self.errors_count}")
        self.logger.info(f" Close reason: {reason}")
      