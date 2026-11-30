// Render the user-supplied SVG as a logo-only social sharing image.
// Run with NODE_PATH pointing to the installed @resvg/resvg-js package.
const fs = require('node:fs');
const path = require('node:path');
const { Resvg } = require('@resvg/resvg-js');
const root = path.resolve(__dirname, '..');
const mark = fs.readFileSync(path.join(root, 'source-assets/social/school-logo.svg'), 'utf8')
  .replace(/<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '');
// Preserve the original 256 x 256 viewBox proportions inside a 500 px square.
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
<rect width="1200" height="630" fill="#ffffff"/>
<g transform="translate(350 65) scale(1.953125)">${mark}</g>
</svg>`;
fs.writeFileSync(path.join(root, 'source-assets/social/school-share-logo-v3.svg'), svg);
fs.writeFileSync(path.join(root, 'dist/assets/school-share-logo-v3.png'), new Resvg(svg).render().asPng());
