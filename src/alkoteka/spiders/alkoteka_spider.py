from urllib.parse import quote, urlencode

import pydantic
import scrapy
from scrapy import http

from alkoteka.utils import get_current_page_from_url, get_next_page_url

from . import models

API_PRODUCT_BASE_URL = "https://alkoteka.com/web-api/v1/product"

PRODUCT_URL_META_KEY = "product_url"

CITIES = {
    "krasnodar": "4a70f9e0-46ae-11e7-83ff-00155d026416",
    "moskva": "396df2b5-7b2b-11eb-80cd-00155d039009",
    "sochi": "985b3eea-46b4-11e7-83ff-00155d026416",
}

CATEGORIES = [
    "slaboalkogolnye-napitki-2",
    "krepkiy-alkogol",
    "vino",
]


class AlkotekaSpider(scrapy.Spider):
    """
    Attributes:
        depth (int): How many pages spider should go through.
        If depth = 0 then it will go while next page exists.
    """

    name = "alkoteka"
    depth = 3
    city_uuid = CITIES["krasnodar"]

    async def start(self):
        query_params = {
            "city_uuid": self.city_uuid,
            "root_category_slug": "",  # get products within this category
            "page": 1,
            "per_page": 75,
        }

        for cat in CATEGORIES:
            query_params["root_category_slug"] = cat
            url = API_PRODUCT_BASE_URL + "?" + urlencode(query_params, quote_via=quote)
            yield scrapy.Request(url=url, callback=self.parse, meta={"current_page": 1})

    def parse_product_detail(self, response: http.JsonResponse):
        data = response.json()
        url = response.meta.get(PRODUCT_URL_META_KEY)
        if not url:
            self.logger.error("no product url in meta")
            return
        try:
            product_details = models.ProductDetailResponse.model_validate(data["results"], extra="ignore")
            item = models.Product.parse_from_response(product_details)
        except pydantic.ValidationError as e:
            self.logger.error("failed to parse data (url: %s): %s", response.url, e)
            return

        item.url = url
        yield item

    def parse(self, response: http.JsonResponse):
        data = response.json()
        try:
            product_list = models.ProductListResponse.model_validate(data, extra="ignore")
        except pydantic.ValidationError as e:
            self.logger.error("failed to parse data (url: %s): %s", response.url, e)
            return

        for product in product_list.results:
            url = API_PRODUCT_BASE_URL + f"/{product.slug}" + f"?city_uuid={self.city_uuid}"

            yield scrapy.Request(
                url=url,
                callback=self.parse_product_detail,
                meta={
                    PRODUCT_URL_META_KEY: product.product_url,  # product details endpoint does not contain product_url
                },
            )

        if product_list.meta.has_more_pages:
            if self.depth:  # sometimes you don't want to get all results
                current_page = get_current_page_from_url(response.url)
                if current_page + 1 > self.depth:
                    return

            new_url = get_next_page_url(response.url)
            yield scrapy.Request(
                url=new_url,
                callback=self.parse,
            )
