import html
import json
import os
import re
from datetime import date
from pathlib import Path
from urllib.parse import quote


ROOT = Path(__file__).resolve().parent
SITE_URL = os.environ.get(
    "SITE_URL",
    "https://lishu-floral-creations.pages.dev",
).rstrip("/")
if not SITE_URL.startswith(("https://", "http://")):
    raise ValueError("SITE_URL must be an absolute HTTP or HTTPS URL")


def category_slug(category):
    return re.sub(r"[^a-z0-9]+", "-", category.lower()).strip("-")


def replace_region(text, start_marker, end_marker, content):
    pattern = re.compile(
        re.escape(start_marker) + r".*?" + re.escape(end_marker),
        re.DOTALL,
    )
    replacement = f"{start_marker}\n{content}\n{end_marker}"
    result, count = pattern.subn(lambda _: replacement, text)
    if count != 1:
        raise ValueError(f"Expected one region: {start_marker}")
    return result


def product_card(product, whatsapp_number):
    name = html.escape(product["name"])
    description = html.escape(product["description"])
    category = html.escape(product["category"])
    slug = html.escape(product["slug"], quote=True)
    category_class = category_slug(product["category"])
    price = html.escape(product["price"])
    image = html.escape(product["image"], quote=True)
    image_640 = html.escape(product["image_640"], quote=True)
    image_alt = html.escape(f"{product['name']} handmade gift", quote=True)
    image_width = int(product["image_width"])
    image_height = int(product["image_height"])
    whatsapp_text = quote(product["whatsapp_message"], safe="")
    order_url = f"https://wa.me/{whatsapp_number}?text={whatsapp_text}"
    return (
        f'<div class="col-sm-6 col-lg-3 product-item category-{category_class}" id="product-{slug}">'
        '<article class="product-card"><div class="product-image-wrap">'
        f'<img src="{image}" srcset="{image_640} 640w, {image} 1280w" '
        'sizes="(max-width: 575px) 100vw, (max-width: 991px) 50vw, 25vw" '
        f'alt="{image_alt}" width="{image_width}" height="{image_height}" '
        'loading="lazy" decoding="async">'
        f'<div class="product-category">{category}</div></div>'
        f'<div class="product-body"><h3>{name}</h3><p>{description}</p>'
        f'<div class="product-footer"><span class="price">{price}</span>'
        f'<a class="whatsapp-order" href="{order_url}" target="_blank" rel="noopener" '
        f'aria-label="Order {name} via WhatsApp"><i class="bi bi-whatsapp"></i>'
        '<span>Order</span></a></div></div></article></div>'
    )


def contact_details(site):
    phone_href = re.sub(r"[^+\d]", "", site["phone"])
    phone_text = html.escape(site["phone"])
    email = html.escape(site["email"])
    address = html.escape(site["address"])
    return (
        f'<a href="tel:{phone_href}"><i class="bi bi-telephone"></i>'
        f'<span><small>Call us</small>{phone_text}</span></a>'
        f'<a href="mailto:{email}"><i class="bi bi-envelope"></i>'
        f'<span><small>Email us</small>{email}</span></a>'
        '<div><i class="bi bi-geo-alt"></i>'
        f'<span><small>Visit us</small>{address}</span></div>'
    )


def map_link(site):
    url = html.escape(site["map_url"], quote=True)
    return (
        f'<a href="{url}" target="_blank" rel="noopener" aria-label="Open Google Maps">'
        '<div><i class="bi bi-map"></i><span>Open Google Maps</span></div></a>'
    )


def structured_data(products, site):
    graph = [{
        "@type": "LocalBusiness",
        "name": site["business_name"],
        "url": f"{SITE_URL}/",
        "telephone": site["phone"],
        "email": site["email"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": site["address"],
            "addressLocality": "Bengaluru",
            "addressRegion": "Karnataka",
            "postalCode": "560024",
            "addressCountry": "IN",
        },
    }]
    for product in products:
        item = {
            "@type": "Product",
            "name": product["name"],
            "description": product["description"],
            "image": f"{SITE_URL}/{product['image']}",
            "category": product["category"],
            "brand": {"@type": "Brand", "name": site["business_name"]},
        }
        if product["price_value"] is not None:
            item["offers"] = {
                "@type": "Offer",
                "priceCurrency": "INR",
                "price": product["price_value"],
                "availability": "https://schema.org/InStock",
                "url": f"{SITE_URL}/#product-{product['slug']}",
            }
        graph.append(item)
    return (
        '<script type="application/ld+json">'
        + json.dumps(
            {"@context": "https://schema.org", "@graph": graph},
            ensure_ascii=False,
        ).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
        + "</script>"
    )


def main():
    site = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
    products = json.loads((ROOT / "products.json").read_text(encoding="utf-8"))
    if not re.fullmatch(r"\d{8,15}", site.get("whatsapp_number", "")):
        raise ValueError("site.json whatsapp_number must contain country-code digits only")
    if not isinstance(products, list) or not products:
        raise ValueError("products.json must contain at least one product")
    for product in products:
        required = {
            "name", "slug", "category", "description", "price",
            "price_value", "image", "image_640", "image_width",
            "image_height", "whatsapp_message",
        }
        missing = required.difference(product)
        if missing:
            raise ValueError(f"{product.get('name', 'Product')} missing: {sorted(missing)}")
        for field in ("image", "image_640"):
            if not (ROOT / product[field]).is_file():
                raise FileNotFoundError(ROOT / product[field])

    index_path = ROOT / "index.html"
    index = index_path.read_text(encoding="utf-8")
    filters = "".join(
        f'<button class="category-pill" data-filter="category-{category_slug(category)}" '
        f'type="button">{html.escape(category)}</button>'
        for category in site["categories"]
    )
    cards = "\n".join(
        product_card(product, site["whatsapp_number"])
        for product in products
    )
    index = replace_region(
        index,
        "<!-- CATEGORY_FILTERS_START -->",
        "<!-- CATEGORY_FILTERS_END -->",
        filters,
    )
    index = replace_region(
        index,
        "<!-- PRODUCT_CARDS_START -->",
        "<!-- PRODUCT_CARDS_END -->",
        cards,
    )
    index = replace_region(
        index,
        "<!-- STRUCTURED_DATA_START -->",
        "<!-- STRUCTURED_DATA_END -->",
        structured_data(products, site),
    )
    index = replace_region(
        index,
        "<!-- CONTACT_DETAILS_START -->",
        "<!-- CONTACT_DETAILS_END -->",
        contact_details(site),
    )
    index = replace_region(
        index,
        "<!-- MAP_LINK_START -->",
        "<!-- MAP_LINK_END -->",
        map_link(site),
    )
    index = re.sub(
        r'(<a class="btn btn-outline-light btn-lg" href=")[^"]*(" target="_blank")',
        lambda match: (
            f"{match.group(1)}https://wa.me/{site['whatsapp_number']}?"
            "text=Hello%2C%20I%20would%20like%20to%20know%20more%20about%20your%20products"
            f"{match.group(2)}"
        ),
        index,
    )
    index = re.sub(
        r'(<form action=")[^"]*(" method="POST")',
        lambda match: (
            f"{match.group(1)}https://formsubmit.co/{site['email']}{match.group(2)}"
        ),
        index,
    )
    index = re.sub(
        r'(<meta property="og:url" content=")[^"]*(">)',
        lambda match: f"{match.group(1)}{SITE_URL}/{match.group(2)}",
        index,
    )
    index = re.sub(
        r'(<meta property="og:image" content=")[^"]*(">)',
        lambda match: (
            f"{match.group(1)}{SITE_URL}/assets/images/"
            f"IMG_20261121_084449.webp{match.group(2)}"
        ),
        index,
    )
    index = re.sub(
        r'(<link rel="canonical" href=")[^"]*(">)',
        lambda match: f"{match.group(1)}{SITE_URL}/{match.group(2)}",
        index,
    )
    index_path.write_text(index, encoding="utf-8")

    for filename in ("privacy-policy.html", "terms.html"):
        page = ROOT / filename
        content = page.read_text(encoding="utf-8")
        email = html.escape(site["email"])
        content = re.sub(
            r'href="mailto:[^"]+">[^<]+</a>',
            lambda _: f'href="mailto:{email}">{email}</a>',
            content,
        )
        content = re.sub(
            r'(<link rel="canonical" href=")[^"]*(">)',
            lambda match: (
                f"{match.group(1)}{SITE_URL}/{filename}{match.group(2)}"
            ),
            content,
        )
        page.write_text(content, encoding="utf-8")

    today = date.today().isoformat()
    locations = ("", "privacy-policy.html", "terms.html")
    sitemap_items = "\n".join(
        f"  <url><loc>{SITE_URL}/{path}</loc><lastmod>{today}</lastmod></url>"
        for path in locations
    )
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{sitemap_items}\n"
        "</urlset>\n",
        encoding="utf-8",
    )
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n",
        encoding="utf-8",
    )
    print(f"Built {len(products)} products for {SITE_URL}")


if __name__ == "__main__":
    main()
