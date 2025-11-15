import scrapy
from scrapy.loader import ItemLoader
from urllib.parse import urljoin
from projet_scrapy.items import AuthorItem

class AuthorsSpider(scrapy.Spider):
    name = "authors"
    allowed_domains = ["quotes.toscrape.com"]
    start_urls = ["https://quotes.toscrape.com/"]

    custom_settings = {
        'FEEDS': {
            'data/exports/%(name)s_%(time)s.json': {'format': 'json', 'indent': 4, 'overwrite': True},
        }
    }

    def parse(self, response):
        # Deduplicate author links on the page
        links = response.css('div.quote span a::attr(href)').getall()
        for href in sorted(set(links)):
            yield response.follow(href, callback=self.parse_author)

        next_page = response.css('li.next a::attr(href)').get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def parse_author(self, response):
        loader = ItemLoader(item=AuthorItem(), response=response)
        loader.add_css('name', 'h3.author-title::text')
        loader.add_css('birth_date', '.author-born-date::text')
        loader.add_css('birth_place', '.author-born-location::text')
        loader.add_css('description', '.author-description::text')
        loader.add_value('author_url', response.url)
        yield loader.load_item()
