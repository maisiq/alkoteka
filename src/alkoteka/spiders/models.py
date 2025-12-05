import datetime as dt
from enum import StrEnum

from pydantic import BaseModel

# Data structure reference

"""
{
    # Дата и время сбора товара в формате timestamp.
    "timestamp": int,
    # Уникальный код товара.
    "RPC": "str",
    # Ссылка на страницу товара.
    "url": "str",
    # Заголовок/название товара
    # (! Если в карточке товара указан цвет или объем, но их нет в названии, необходимо добавить их в title
    # в формате: "{Название}, {Цвет или Объем}").
    "title": "str",
    # Список маркетинговых тэгов, например: ['Популярный', 'Акция', 'Подарок'].
    # Если тэг представлен в виде изображения собирать его не нужно.
    "marketing_tags": ["str"],
    # Бренд товара.
    "brand": "str",
    # Иерархия разделов, например: ['Игрушки', 'Развивающие и интерактивные игрушки', 'Интерактивные игрушки'].
    "section": ["str"],
    "price_data": {
        "current": float,  # Цена со скидкой, если скидки нет то = original.
        "original": float,  # Оригинальная цена.
        # Если есть скидка на товар то необходимо вычислить процент скидки и записать формате:
        # "Скидка {discount_percentage}%".
        "sale_tag": "str",
    },
    "stock": {
        "in_stock": bool,  # Есть товар в наличии в магазине или нет.
        "count": int,  # Если есть возможность получить информацию о количестве оставшегося товара в наличии, иначе 0.
    },
    "assets": {
        "main_image": "str",  # Ссылка на основное изображение товара.
        "set_images": ["str"],  # Список ссылок на все изображения товара.
        "view360": ["str"],  # Список ссылок на изображения в формате 360.
        "video": ["str"],  # Список ссылок на видео/видеообложки товара.
    },
    "metadata": {
        "__description": "str",  # Описание товара
        # Также в metadata необходимо добавить все характеристики товара которые могут быть на странице.
        # Например: Артикул, Код товара, Цвет, Объем, Страна производитель и т.д.
        # Где KEY - наименование характеристики.
        "KEY": "str",
        "KEY": "str",
        "KEY": "str",
    },
    # Кол-во вариантов у товара в карточке
    # (За вариант считать только цвет или объем/масса. Размер у одежды или обуви вариантами не считаются).
    "variants": int,
}
"""


# List of products grouped by primary category
# Example:
# https://alkoteka.com/web-api/v1/product?city_uuid=4a70f9e0-46ae-11e7-83ff-00155d026416&root_category_slug=krepkiy-alkogol

class ProductListResponse(BaseModel):
    results: list["ProductListResult"]
    meta: "ProductListMeta"


class ProductListResult(BaseModel):
    slug: str
    product_url: str


class ProductListMeta(BaseModel):
    has_more_pages: bool


# Product details reponse scheme
# Example:
# https://alkoteka.com/web-api/v1/product/noblkort-xo_97257?city_uuid=4a70f9e0-46ae-11e7-83ff-00155d026416

class ProductDetailResponse(BaseModel):
    uuid: str
    name: str
    category: "ProductCategory"
    price: float
    prev_price: float | None = None
    price_details: list["ProductPriceDetails"] | None = None
    description_blocks: list["DescriptionBlock"]
    text_blocks: list["TextBlock"]
    available: bool
    quantity_total: int
    image_url: str


class ProductPriceDetails(BaseModel):
    prev_price: float | None = None
    price: float
    title: str | None = ""


class TextBlock(BaseModel):
    title: str
    content: str


class ProductCategory(BaseModel):
    name: str
    parent: dict | None = None


class DescriptionBlockType(StrEnum):
    SELECT = "select"
    RANGE = "range"
    FLAG = "flag"


class DescriptionBlock(BaseModel):
    type: DescriptionBlockType
    title: str
    values: list[dict] | None = None
    min: str | float | None = None
    max: str | float | None = None
    enabled: bool | None = None
    unit: str = ""


# Class which represents desired data format

class Product(BaseModel):
    timestamp: int | float
    RPC: str
    url: str
    title: str
    section: list[str]
    stock: dict
    assets: dict
    price_data: dict
    metadata: dict
    marketing_tags: list[str]
    brand: str
    variants: int

    @classmethod
    def parse_from_response(cls, response: ProductDetailResponse):
        section = []
        if response.category.parent is not None:
            section.append(response.category.parent["name"])
        section.append(response.category.name)

        current_price = response.price
        if response.prev_price:
            original_price = response.prev_price
        else:
            original_price = current_price

        if current_price != original_price:
            discount = int(100 - (current_price / original_price) * 100)
            sale_tag = f"Скидка {discount}%"
        else:
            sale_tag = ""

        metadata = {}
        for block in response.description_blocks:
            if block.type == DescriptionBlockType.SELECT:
                metadata[block.title] = str(block.values[0]["name"]) + str(block.unit)  # values.len always eq 1
            elif block.type == DescriptionBlockType.RANGE:
                value = f"{block.max}{block.unit}"
                if block.min != block.max:
                    value = f"{block.min} - " + value
                metadata[block.title] = value
            elif block.type == DescriptionBlockType.FLAG:
                metadata[block.title] = block.enabled

        for block in response.text_blocks:
            if block.title == "Описание":
                metadata["__description"] = block.content
                break

        if response.price_details:
            marketing_tags = [p.title for p in response.price_details]
        else:
            marketing_tags = []

        return cls(
            timestamp=int(dt.datetime.now(dt.UTC).timestamp()),
            RPC=response.uuid,
            url="",
            title=response.name,
            section=section,
            stock={
                "in_stock": response.available,
                "count": response.quantity_total,
            },
            assets={
                "main_image": response.image_url,
                "set_images": [],
                "view360": [],
                "video": [],
            },
            price_data={
                "current": current_price,
                "original": original_price,
                "sale_tag": sale_tag,
            },
            metadata=metadata,
            marketing_tags=marketing_tags,
            brand=str(metadata.get("Бренд")) or "",
            variants=1,
        )
