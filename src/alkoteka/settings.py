BOT_NAME = "alkoteka"

SPIDER_MODULES = ["alkoteka.spiders"]
NEWSPIDER_MODULE = "alkoteka.spiders"

ADDONS = {}


# Crawl responsibly by identifying yourself (and your website) on the user-agent
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

# Obey robots.txt rules
ROBOTSTXT_OBEY = True

# Concurrency and throttling settings
CONCURRENT_REQUESTS = 16
CONCURRENT_REQUESTS_PER_DOMAIN = 1
DOWNLOAD_DELAY = 2
RANDOMIZE_DOWNLOAD_DELAY = True


# Enable or disable downloader middlewares
DOWNLOADER_MIDDLEWARES = {
    # "rotating_proxies.middlewares.RotatingProxyMiddleware": 610,
    # "rotating_proxies.middlewares.BanDetectionMiddleware": 620,
}

# Export
FEED_EXPORT_ENCODING = "utf-8"
FEED_EXPORT_INDENT = 4


# LOGGING
LOG_LEVEL = "INFO"


# PROXY
ROTATING_PROXY_LIST = [
    "45.80.228.97:8080",  # change it
    "176.126.103.194:44214",  # change it
]
