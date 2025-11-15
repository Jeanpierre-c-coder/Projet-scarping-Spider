from scrapy import signals

class ProjetScrapyDownloaderMiddleware:
    """Middleware personnalisé pour le projet"""

    @classmethod
    def from_crawler(cls, crawler):
        middleware = cls()
        crawler.signals.connect(middleware.spider_opened, signal=signals.spider_opened)
        crawler.signals.connect(middleware.spider_closed, signal=signals.spider_closed)
        return middleware

    def process_request(self, request, spider):
        request.headers['X-Scrapy-Project'] = 'Projet_Scrapy_Premium'
        request.headers['Accept-Language'] = 'fr-FR,fr;q=0.9,en;q=0.8'
        return None

    def process_response(self, request, response, spider):
        if response.status != 200:
            spider.logger.warning(f" Response status {response.status} for {request.url}")
        return response

    def spider_opened(self, spider):
        spider.logger.info(f"Spider {spider.name} started!")

    def spider_closed(self, spider):
        spider.logger.info(f" Spider {spider.name} finished!")
