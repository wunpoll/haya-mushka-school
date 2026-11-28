BEIT CHAYA MUSHKA
Buildless Russian-language charity landing page and /donate/ payment handoff.
Edit dist/index.html, dist/donate/index.html, dist/style.css and dist/app.js directly.
All photographs and school logo are supplied by the user. Images are resized web copies.
Font files and licenses come from the existing Hanukkah Hilton project.

CONTENT AUTHORITY
The user requested inclusion of Beit_Chaya_Mushka_RU.pdf on 25 November 2026.
Its page 2 specifies NIS 240,000 annual house rental (20,000 monthly) and a separate
NIS 14,000,000 target for land acquisition and permanent school construction.
It also reports about NIS 180,000 monthly operating costs: 158,000 for teachers
and 22,000 for maintenance, separate from the new rental collection pending clarification.
The earlier NIS 2,000,000 annual operating estimate from the user's initial brief
remains explained in the FAQ, without inventing a combined fundraising total.
Pages 1 and 3 inform the narrative about continued teaching, family support and
future generations. The appeal names the forming support committee and signatories
Yudit Sorkina and Avishag Solomon. The supplied PDF is linked from the page.
Figures and circumstances are attributed to the supplied appeal and school leadership.
No fundraising progress or independently verified award is asserted.

DONATIONS: checked 20 November 2026
https://fjwc.ru/donate/ sends X-Frame-Options: SAMEORIGIN, so iframe embedding is blocked.
The user approved general FJWC donations with a clear notice.
The form reproduces the public POST handoff to https://yookassa.ru/integration/simplepay/payment
with shopId=347774, customerNumber=Пожертвование, and sum in RUB.
These recipient values are public form fields, not credentials.
The page clearly states this is NOT a confirmed school-earmarked payment.
A required acknowledgment precedes payment. No donor/card data is stored locally.
An official FJWC form link remains available. Addressed school support uses the published
Congress email and phone. No payment was submitted during QA.

Supplied PDFs and original media remain in the user's Downloads folder.

TYPOGRAPHY
After editing HTML copy, run python3 typography.py. It binds the final two words of each sentence or explicit line using non-breaking spaces, preserving inline markup. The browser balances text and scales oversized heading pairs within narrow containers.

INLINE DONATION FORM
The landing page #donate section and /donate/ use templates/donation-form.html.
Edit that template for form changes; run python3 build.py to synchronize both copies,
protect final word pairs, and update asset cache keys. The landing page support links
scroll directly to #donate. Checkout remains a full-page POST navigation to YooKassa.
Responsive layout uses two equal flexible columns above 900px and a single column below.
School video is muted by default and never autoplays.

SCHOOL COLOURS
Primary brand #B53E7A, plum text, white and blush surfaces. The school-mark CSS mask
uses the original school logo alpha to render its artwork in the exact brand colour.

SCHOOL VIDEO GALLERY
The 3:44 appeal film (12.24.45) is featured above eight distinct short clips.
The 5:35 film (12.24.44) was removed at the user’s request. The appeal poster
is a real frame at 00:01, showing pupils together. The older 12.09.30 edit repeats the appeal film and is not duplicated;
12.18.08 and 12.18.09 are byte-identical duplicates of 12.17.05 and 12.17.07.
media.json records each source filename, checksum, duration and final web size.
Edit labels/order there and section copy in templates/school-media.html, then run
python3 build.py. Posters are actual silent frame extractions. Files are H.264 MP4
with fast-start metadata; the untouched originals remain in Downloads.
All videos use muted, playsinline, preload=none and no autoplay. Native controls
work without JavaScript. Enhanced play buttons start muted and pause other clips.
Play buttons have no visible text label. On devices with a fine pointer and hover,
the circle appears on hover or keyboard focus; touch devices keep it visible.
Test playback behavior with node tests/media.test.cjs. No payment was submitted.

MONEY TYPOGRAPHY
Amounts use ordinary spaces, CSS nowrap and word-spacing. The currency symbol
uses one inline span at the same font size and line height, with weight 700.
The typography pass preserves ordinary spaces inside amounts and preset buttons.


MULTILINGUAL PAGES (28 November 2026)
Russian, English and Hebrew are rendered as independent static pages at /ru/, /en/ and /he/. Each locale also has a /donate/ page. The original / and /donate/ addresses remain Russian aliases.
Edit Russian page content in templates/page.html and templates/donate-page.html. Donation and media templates remain shared. translations.json maps source text to English and Hebrew. build.py fails when a translated string is missing. Do not edit generated dist HTML. CSS and JavaScript remain in dist/style.css and dist/app.js.
Run python3 build.py, then python3 -m unittest discover -s tests -p 'test_*.py' -v. Run node tests/media.test.cjs for muted-playback behavior.
The language menu matches the Hanukkah site's disclosure pattern. It works without JavaScript; Escape and outside-click dismissal enhance it. Locale switching on a donation page stays on a donation page. Links to the Hanukkah site use the matching language.
Hebrew uses RTL layout and the bundled Frank Ruhl Libre font for headings and school branding. Money, telephone numbers, email addresses and video durations retain LTR ordering. No videos play automatically; the existing mute defaults remain.
The linked appeal PDF remains the original Russian document and is labelled as Russian in English and Hebrew. Media content has not been dubbed or subtitled as part of the page translation.
