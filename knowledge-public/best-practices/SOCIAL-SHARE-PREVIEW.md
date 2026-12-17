# Social Share Preview · standard for all website projects

**Checker:** a small script that fetches the page and validates the Open Graph / Twitter tags below. Run it after every deploy.

## Waarom

Every site that goes live without social-share tags is shared as a bare link without an image (WhatsApp/Facebook/LinkedIn). One checker run after deploy catches it.

## De eisen (elke publieke pagina, minimaal de homepage)

| Tag | Eis |
|---|---|
| `og:title` | 30-60 tekens (hard max 90). Niet de kale sitenaam. |
| `og:description` | 55-200 tekens (hard max 300). Niet de korte tagline. |
| `og:image` | Breed, **1200×630** (ratio 1.91:1, tolerantie ±0.25), < 5MB, absoluut https-URL. |
| `og:image:width/height/alt` | Meegeven wanneer bekend. |
| `og:url`, `og:type`, `og:site_name`, `og:locale` | Aanwezig; og:locale territory-qualified (`en_US`, niet `en`) en passend bij de getoonde taal. |
| `twitter:card` | `summary_large_image` zodra er een brede afbeelding is. |
| `twitter:title/description/image` | Zelfde lengte-eisen; image mag terugvallen op og:image maar zet hem expliciet. |

Meertalige sites: titel/beschrijving per taal, og:locale per taalpad, og:url =
de taalspecifieke URL (LinkedIn/Pinterest cachen op og:url ).

## Implementatie per stack

- **WordPress (multi-tenant platform):** activate the SEO plugin (it is not part of the activation script) and set the homepage options:
  `seo_god_optimizer_homepage_title[_{lang}]`,
  `seo_god_optimizer_homepage_description[_{lang}]`,
  `seo_god_optimizer_homepage_social_image` (attachment-ID, 1200×630-crop).
  Use a one-shot config script to set the homepage options.
- **WordPress (overig):** zelfde tags via het actieve SEO-mechanisme van die site.
- **Statisch/eigen thema:** meta-tags in de head-partial; share-afbeelding als
  vast asset `social-share-1200x630.jpg` in het thema.
- **SPA/React:** tags moeten in de SERVER-respons staan (scrapers draaien geen
  JS). Client-side injectie telt niet.

## Verificatie (verplicht vóór oplevering)

```
python check-social-preview.py https://<site>/ [https://<site>/nl/ ...]
```

Exit 0 zonder warnings = klaar. Bij een bestaande site die al eerder gedeeld
is: preview-caches verversen via Facebook Sharing Debugger ("Scrape Again");
WhatsApp cachet previews dagenlang zonder forceermogelijkheid.

Sweep over many sites: keep the URLs in a text file and loop the checker over it.
