# tvz remote website – design source (Claude Design export)

Approved design (proposal B) from Claude Design, in its `.dc.html` component format. NOT the production site: rebuild as a plain static site.

- `home.dc.html` – home page. Imports `RemoteScreen.dc.html` and `LockScreen.dc.html` (phone mockups).
- `Support.dc.html`, `Privacy.dc.html`, `Terms.dc.html` – /support, /privacy, /terms.
- Lists in `renderVals()` (FAQ, pricing, support groups, legal sections) are page copy.
- `{{...}}`, `<sc-for>`, `<sc-if>`, `<dc-import>`, `data-props` are design-tool syntax: replace with static HTML.
- `Support.dc.html` links mean `/support` etc. Keep placeholders `[APP STORE LINK]`, `[COMPANY NAME]`, `[ADDRESS]`, `[COUNTRY]`, `[LAUNCH DATE]` visible until filled.
- Brand: bg #2A1B17, surface #3A2621 / #4A3530, track #6B544D, text #FFF4E6, text-2 #BFA9A0, coral #FF5B4A, sun #FFC93C (highlight only), success #36C9A0. Fonts Outfit 400–800, JetBrains Mono for small labels.
- Logo and icons: `brand/` (see brand/README.md).
