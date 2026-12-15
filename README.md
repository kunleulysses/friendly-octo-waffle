# Wet Oracle — First Pond

A static storefront preview for ten hand-drawn frog relics. Each relic is $6, and the complete collector set is $42. Visitors can build a cart and complete a simulated order. The preview does not collect payments or send launch emails.

![Ten First Pond frog relics arranged in two rows](sprite.webp)

## Open the collection

From a clone, run the following command and open [the local storefront](http://127.0.0.1:8000/).

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

For a quick walkthrough, add one $6 relic, close the cart, then add the $42 collector set. The cart should show $48. Refresh the page to check persistence, then complete the preview order. The cart count returns to zero. [Browser test](tests/preview.py)

The preview loads the artwork and cart code from the same checkout. Most browsers save the cart between visits. When browser storage is blocked or full, the cart still works for the current page visit.

## Curator’s guide

| File | Contents |
| --- | --- |
| [index.html](index.html) | Collection layout, collector-set presentation and preview checkout copy. |
| [sprite.webp](sprite.webp) | The ten relic illustrations in a five-column, two-row sheet. |
| [storefront.js](storefront.js) | Relic names, descriptions, cart state and simulated checkout. The catalog order follows the artwork sheet. |
| [404.html](404.html) | Fallback storefront for a static host. Keep the layout and copy aligned with the main page. |

The fallback locates files at the site root or under the original GitHub Pages project path, `/friendly-octo-waffle/`. For a different project subdirectory, update the fallback’s asset base before publishing.

## Check the preview

The browser test uses Python 3, Playwright and Chromium. Install the test dependencies once in a Python environment.

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
python3 tests/preview.py
```

If Chromium or Chrome is already installed, set `CHROMIUM_PATH` to its executable instead of downloading Chromium. The test starts a temporary local server and exercises both pages, malformed and unavailable storage, saved cart totals, removal, product artwork, deep fallback URLs and simulated checkout.
