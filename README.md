# Zenvoy Mobility website

Car and driver hire in Lagos. A plain static site on GitHub Pages: HTML, one stylesheet, one small script, self-hosted fonts. No framework.

## Pages

| Address | What it is |
| --- | --- |
| `/` | Home: hero, cars, how it works, booking form |
| `/cars/` | Every car with photos and "from" prices |
| `/corporate/` | For companies |
| `/faq/` | Questions |
| `/contact/` | Contact details and booking form |
| `/services/`, `/electric/`, `/how-it-works/`, `/book/` | Old addresses that now forward to the new pages |

## Changing prices, cars or words

All pages are made by `tools/build.py`. Prices and cars are in the `CARS` list near the top.
Set `price=None` to show "Ask for price". Then run:

```
python3 tools/build.py
```

and commit the changed files.

## Booking form

The form does not send anything by itself. It opens WhatsApp to 0810 721 7858 with the customer's details filled in, and the customer presses send.

## Photos and logo

- `assets/img/cars/`: Zenvoy's own car photos, number plates blurred.
- `assets/img/logo/`: the Zenvoy logo files. Use these, never a redrawn logo.
