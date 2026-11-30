// Render the existing school identity as compact sharing thumbnails.
// Run with NODE_PATH pointing to the installed @resvg/resvg-js package.
const fs = require('node:fs');
const path = require('node:path');
const { Resvg } = require('@resvg/resvg-js');
const root = path.resolve(__dirname, '..');
const mark = fs.readFileSync(path.join(root, 'source-assets/social/school-logo.svg'), 'utf8').replace(/<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '');
const captions = {
  ru: { lines: ['Бейт Хая', 'Мушка'], sub: 'Школа для 150 девочек', family: 'Cormorant Garamond', size: 100 },
  en: { lines: ['Beit Chaya', 'Mushka'], sub: 'A school for 150 girls', family: 'Cormorant Garamond', size: 100 },
  he: { lines: ['בית חיה', 'מושקא'], sub: 'בית ספר ל־150 תלמידות', family: 'Frank Ruhl Libre', size: 96 },
};
for (const [locale, item] of Object.entries(captions)) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
<rect width="1200" height="630" fill="#ffffff"/>
<g transform="translate(92 135) scale(1.40625)">${mark}</g>
<g fill="#342832" font-family="${item.family}" font-size="${item.size}" font-weight="400">
<text x="790" y="259" text-anchor="middle">${item.lines[0]}</text>
<text x="790" y="365" text-anchor="middle">${item.lines[1]}</text>
</g>
<text x="790" y="428" text-anchor="middle" font-family="${locale === 'he' ? 'Frank Ruhl Libre' : 'Manrope'}" font-size="28" fill="#B53E7A">${item.sub}</text>
</svg>`;
  fs.writeFileSync(path.join(root, `source-assets/social/school-share-${locale}-v2.svg`), svg);
  const renderer = new Resvg(svg, {font: {loadSystemFonts: false, fontFiles: ['font-1.ttf', 'font-5.ttf', 'frank-ruhl-libre-regular.ttf'].map(f => path.join(root, 'dist/assets', f))}});
  fs.writeFileSync(path.join(root, `dist/assets/school-share-${locale}-v2.png`), renderer.render().asPng());
}
