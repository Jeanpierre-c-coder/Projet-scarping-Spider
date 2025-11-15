import os
from datetime import datetime

# Ensure log/output folders exist even when running "scrapy crawl"
os.makedirs('logs', exist_ok=True)
os.makedirs('data/exports', exist_ok=True)

BOT_NAME = 'Projet_Scrapy'

SPIDER_MODULES = ['projet_scrapy.spiders']
NEWSPIDER_MODULE = 'projet_scrapy.spiders'

ROBOTSTXT_OBEY = True

# It's okay to keep a fallback UA; a rotating UA middleware is also configured below.
USER_AGENT = 'Projet_Scrapy_Etudiant (+https://github.com/votre-repo)'

CONCURRENT_REQUESTS = 16
CONCURRENT_REQUESTS_PER_DOMAIN = 8
DOWNLOAD_DELAY = 0.5
RANDOMIZE_DOWNLOAD_DELAY = True

AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1.0
AUTOTHROTTLE_MAX_DELAY = 10.0
AUTOTHROTTLE_TARGET_CONCURRENCY = 2.0

LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s [%(name)s] %(levelname)s: %(message)s'
LOG_DATEFORMAT = '%Y-%m-%d %H:%M:%S'
LOG_FILE = f'logs/scrapy_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'

DEFAULT_REQUEST_HEADERS = {
    'Accept-Language': 'fr-FR,fr;q=0.9,en;q=0.8',
}

FEEDS = {
    'data/exports/%(name)s_%(time)s.json': {
        'format': 'json',
        'encoding': 'utf8',
        'indent': 4,
        'overwrite': True
    },
    'data/exports/%(name)s_%(time)s.csv': {
        'format': 'csv',
        'encoding': 'utf8',
        'fields': ['text', 'author', 'tags', 'author_url', 'scraped_at'],
    },
    'data/exports/%(name)s_%(time)s.xml': {
        'format': 'xml',
        'encoding': 'utf8',
        'item_element': 'quote',
        'root_element': 'quotes'
    }
}

ITEM_PIPELINES = {
    'projet_scrapy.pipelines.DataCleaningPipeline': 100,
    'projet_scrapy.pipelines.ValidationPipeline': 200,
    'projet_scrapy.pipelines.DuplicatesPipeline': 300,
    'projet_scrapy.pipelines.MongoDBPipeline': 400,
}

DOWNLOADER_MIDDLEWARES = {
    # Comment out the fake-useragent middleware if you don't have it installed
    # 'scrapy_fake_useragent.middleware.RandomUserAgentMiddleware': 400,
    'scrapy.downloadermiddlewares.retry.RetryMiddleware': 500,
    'projet_scrapy.middlewares.ProjetScrapyDownloaderMiddleware': 543,
}

RETRY_ENABLED = True
RETRY_TIMES = 2
RETRY_HTTP_CODES = [500, 502, 503, 504, 522, 524, 408, 429]

DEPTH_LIMIT = 10
DEPTH_PRIORITY = 1

EXTENSIONS = {
    'scrapy.extensions.telnet.TelnetConsole': None,
    'scrapy.extensions.closespider.CloseSpider': 100,
}

CLOSESPIDER_ITEMCOUNT = 1000
CLOSESPIDER_PAGECOUNT = 50
