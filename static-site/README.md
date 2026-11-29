# Lishu Floral Creations - Static Site

This folder is the complete static website to publish. It uses local HTML, CSS, JavaScript, WebP images, and JSON data; no application server is needed.

## Local preview

Open `index.html` directly, or serve this folder locally:

```powershell
python -m http.server 8000 --directory static-site
```

Then open http://127.0.0.1:8000. `products.json` is the product catalogue source and `site.json` contains the public contact details, WhatsApp number, and category list. After editing either JSON file, rebuild the HTML and sitemap:

```powershell
$env:SITE_URL = "https://lishu-floral-creations.pages.dev"
python static-site/build_static.py
```

Use the final public site URL for `SITE_URL`. The default is the Cloudflare Pages project URL shown above; for Netlify, replace it with the URL assigned to the site. The build script uses only the Python standard library.

## Add or update a product

The site publishes prebuilt HTML. Cloudflare Pages does not run the Python generator, so changing only `products.json` and pushing it will redeploy the site but will not update the visible product cards. Rebuild the generated files before pushing:

1. Add the product's full-size WebP image and a 640-pixel-wide WebP image under `static-site/assets/images/`.
2. Add a product object to the array in `products.json`. Use a unique lowercase, hyphenated `slug`; an existing category from `site.json`; both image paths; the full-size image's actual `image_width` and `image_height`; and a WhatsApp prefilled message. Set `price_value` to a decimal string such as `"299.00"`, or `null` for a variable price.

   Example:

   ```json
   {
     "name": "New Bouquet",
     "slug": "new-bouquet",
     "category": "Bouquets",
     "description": "A handmade bouquet for a special occasion.",
     "price": "₹299",
     "price_value": "299.00",
     "image": "assets/images/new-bouquet.webp",
     "image_640": "assets/images/new-bouquet-640.webp",
     "image_width": 1280,
     "image_height": 1920,
     "whatsapp_message": "Hello, I would like to order: New Bouquet"
   }
   ```

3. From the repository root, regenerate the product cards, structured data, and sitemap:

   ```powershell
   $env:SITE_URL = "https://lishu-floral-creations.pages.dev"
   python static-site/build_static.py
   ```

4. Preview `static-site/index.html` locally and check the new image and WhatsApp link.
5. Commit and push the source images, `products.json`, and generated `index.html` and `sitemap.xml` to `migration/static-site`. Cloudflare Pages redeploys automatically after the push.

## Contact form

The form submits to FormSubmit at `lishufloralcreation@gmail.com`. FormSubmit requires the recipient to verify the first activation email before submissions are delivered. The form service is an external processor; this is disclosed in the privacy policy.

## Cloudflare Pages

1. Push the `migration/static-site` branch to GitHub.
2. In Cloudflare, create a Pages project and connect the repository.
3. Set the production branch to `migration/static-site` and the project root to `static-site`.
4. Publish the prebuilt files with no build command and `.` as the output directory.
5. After Cloudflare assigns the project URL, set `SITE_URL` to that URL and run the build script locally; commit and push the regenerated sitemap, robots file, and canonical/structured-data metadata.
6. Add a custom domain in Pages if desired, then set `SITE_URL` to that domain and rebuild.

## Netlify

1. Push the `migration/static-site` branch to GitHub and import it into Netlify.
2. Set the base directory to `static-site`, leave the build command empty, and set the publish directory to `.`.
3. Deploy, copy the assigned `*.netlify.app` URL into `SITE_URL`, run the build script, and push the regenerated metadata.
4. Add a custom domain in Netlify if desired, update `SITE_URL`, and rebuild.

After deployment, verify the form by completing FormSubmit's email confirmation, then submit a test enquiry. Submit the generated `sitemap.xml` in Google Search Console.

## Google Analytics 4

The site uses GA4 Measurement ID `G-9Q0ME94VM5`. The tag is loaded only after a visitor accepts analytics in the consent banner; a rejection is saved, and the footer's **Cookie preferences** button lets visitors change their choice. Accepted visits send page views, product `select_item` events, and `whatsapp_click` events with product details. No contact form fields or WhatsApp message text are sent to Analytics.

To attribute Instagram bio traffic, use this link in the Instagram profile:

`https://lishu-floral-creations.pages.dev/?utm_source=instagram&utm_medium=social&utm_campaign=profile`

In GA4, check **Reports → Realtime** after accepting analytics on the deployed site. The initial GA4 tag setup may take time before other reports are populated.
