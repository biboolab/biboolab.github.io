# Biboo Lab Digital Profile Pages

One small website with a page for Biboo Lab and a page for each client.
NFC tags and QR codes open these pages.

- My page: https://biboolab.github.io/
- A client page: https://biboolab.github.io/<client-name>/   (example: https://biboolab.github.io/demo-cafe/)

## The easy way

Open this folder in VS Code and tell Claude Code what you want, for example:

> Add a new client "kedai-kopi-ali". WhatsApp 012-345 6789, Instagram https://... Then build and deploy.

> Change the TikTok link of kedai-kopi-ali to https://... then build and deploy.

> Remove the client demo-cafe, then build and deploy.

The rest of this file explains how to do it yourself.

## What is in this folder

| Folder / file | What it is | Do I edit it? |
|---|---|---|
| `clients/` | One `.json` file per client. **This is the only thing you normally edit.** | Yes |
| `clients/_biboolab.json` | My own page (the main page at `/`) | Yes |
| `clients/_example.json` | A full example with notes. Copy it for new clients. | No |
| `client-assets/<client-name>/` | The client's logo, named `logo.png` or `logo.svg` | Yes (add logos) |
| `logo/` | Biboo Lab logo files | No |
| `template/profile.html` | The page design shared by every page | Only to change the design |
| `build.py` | Builds the website into `docs/` | No |
| `docs/` | The finished website. **Made automatically; never edit by hand.** It is wiped and rebuilt on every build. | No |

## Add a new client

1. Copy `clients/_example.json` and rename the copy to the client's web name, for example
   `clients/kedai-kopi-ali.json`. Use only **lowercase letters, numbers and dashes**.
   The file name becomes the address: `https://biboolab.github.io/kedai-kopi-ali/`
2. Open the new file and fill in the name, tagline, colours and links. Delete any link the client
   doesn't have. Lines starting with `//` are notes, so you can delete them.
3. (Optional) Logo: make a folder `client-assets/kedai-kopi-ali/` and put the logo inside it as
   `logo.png` or `logo.svg`.
   - A **PNG** logo (square, about 512×512) is best: WhatsApp and Facebook use it as the preview
     picture when the link is shared. If the logo is SVG only, the preview uses the Biboo Lab icon.
   - No logo? The client's name is shown in large bold text instead.
4. Build and deploy (see below).
5. Print the QR code from `docs/kedai-kopi-ali/qr/qr.svg` (best for printing, any size) or
   `qr.png`. Write the page address onto the NFC tag: `https://biboolab.github.io/kedai-kopi-ali/`

## Change a link (or name, colour...)

Open `clients/<client-name>.json`, change the text between the quotes, save, then build and deploy.
The QR code and NFC tag don't change, so you don't need to reprint anything.

## Remove a client

1. Delete `clients/<client-name>.json`
2. Delete the folder `client-assets/<client-name>/` (if there is one)
3. Build and deploy. The page goes offline within a few minutes.

**Example: remove the test client demo-cafe:** delete `clients/demo-cafe.json` and
`client-assets/demo-cafe/`, remove the `"extra"` demo button from `clients/_biboolab.json`, then build and deploy.

## The JSON format

```jsonc
{
  "name": "Kedai Kopi Ali",               // required
  "tagline": "Kopi kampung sejak 1985",    // optional, under the name
  "intro": "Traditional coffee in Kuantan.", // optional, 1-2 sentences
  "logo_includes_name": false,             // true = logo already shows the name
  "logo_includes_tagline": false,          // true = logo already shows the tagline
  "colors": {                              // optional, #RRGGBB
    "primary": "#7A3E1D",                  //   buttons
    "accent": "#E8A33D",                   //   Save Contact button + small line
    "background": "#FBF8F3",               //   page background
    "text": "#1E1B18"                      //   text
  },
  "links": {                               // only filled-in links get a button
    "whatsapp": "012-345 6789",            // any Malaysian format, 0 -> 60 automatically
    "whatsapp_message": "Hi, saya nak tanya",
    "instagram": "https://www.instagram.com/...",
    "tiktok": "https://www.tiktok.com/@...",
    "facebook": "https://www.facebook.com/...",
    "linkedin": "https://www.linkedin.com/in/...",
    "github": "https://github.com/...",
    "google_maps": "https://maps.app.goo.gl/...",
    "shopee": "https://shopee.com.my/...",
    "website": "https://...",
    "phone": "09-512 3456",                // a "Call us" button
    "email": "hello@example.com",
    "extra": [                             // optional extra buttons, shown last (outlined)
      { "label": "Menu", "url": "https://..." },
      { "label": "See a demo page", "url": "demo-cafe/" }   // a page on this site
    ]
  }
}
```

Buttons always appear in this order: WhatsApp, Instagram, TikTok, Facebook, LinkedIn, GitHub, Google Maps, Shopee,
Website, Call, Email, then any "extra" buttons, and **Save Contact** at the end (on every page).

My page has an extra button **"See a demo page"** that opens demo-cafe, so I can show it to customers.
If you delete demo-cafe, also remove that `extra` part from `clients/_biboolab.json`. The build stops
with a clear message if you forget.
Client pages always show a small "Want a page like this? Biboo Lab" line at the bottom.

Rules:
- Every line except the last one inside `{ }` ends with a comma.
- Text is always inside "double quotes".
- Links must start with `https://`.
- If you make a mistake, the build stops and tells you which file and line to fix. Nothing goes online.

## Build and deploy

The easy way: tell Claude Code **"build and deploy"**.

By hand, in a terminal inside this folder:

```
python build.py
git add -A
git commit -m "Update pages"
git push
```

GitHub Pages updates the live site 1-2 minutes after the push.

The build also checks that every QR code scans to the right address.
(One-time setup on a new computer: `pip install qrcode pillow opencv-python`)

## Moving to your own domain later

1. In `build.py`, change the line `SITE_URL = "https://biboolab.github.io/"` to your new address.
2. Add the domain in GitHub → repository Settings → Pages → Custom domain.
3. Build and deploy. GitHub automatically forwards old `biboolab.github.io/...` addresses to the new
   domain, so tags you already sold keep working. New QR codes will show the new address.

All links inside the pages are relative, so nothing else breaks.
