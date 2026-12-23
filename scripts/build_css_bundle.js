const fs = require('fs');
const path = require('path');

const files = [
    'base.css', 'typography.css', 'navigation.css', 'hero-section.css', 'romantic-divider.css',
    'sections-general.css', 'ventures-section.css', 'about-section.css', 'stats-counter.css',
    'services-section.css', 'portfolio-gallery.css', 'team-section.css', 'testimonials.css',
    'cta-section.css', 'blog-section.css', 'contact-section.css', 'footer.css',
    'scroll-to-top.css', 'mobile-nav.css', 'responsive.css', 'ambient-background.css',
    'parallax-hero.css', 'unfolding-invite.css', 'heading-animations.css', 'carousel-3d.css',
    'shimmer-sweep.css', 'signature-reveal.css', 'micro-interactions.css', 'indian-heritage.css',
    'accessibility-reduced-motion.css'
];

const cssDir = path.join(process.cwd(), 'assets', 'css');
let rawBytes = 0;

const bundled = files.map(file => {
    const content = fs.readFileSync(path.join(cssDir, file), 'utf8');
    rawBytes += Buffer.byteLength(content, 'utf8');
    return content
        .replace(/\/\*[\s\S]*?\*\//g, '')
        .replace(/\s+/g, ' ')
        .replace(/\s*([{}:;,>~])\s*/g, '$1')
        .replace(/;}/g, '}')
        .trim();
}).join('\n');

const outPath = path.join(cssDir, 'bundle.min.css');
fs.writeFileSync(outPath, bundled, 'utf8');

const openBraces = (bundled.match(/\{/g) || []).length;
const closeBraces = (bundled.match(/\}/g) || []).length;
console.log({
    files: files.length,
    rawBytes,
    minBytes: Buffer.byteLength(bundled, 'utf8'),
    openBraces,
    closeBraces
});
if (openBraces === 0 || openBraces !== closeBraces) {
    process.exit(1);
}
