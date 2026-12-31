const fs = require('fs');
const path = require('path');

const html = fs.readFileSync(path.join(process.cwd(), 'index.html'), 'utf8');
const js = fs.readFileSync(path.join(process.cwd(), 'assets/js/main.js'), 'utf8');
const cssBundle = fs.readFileSync(path.join(process.cwd(), 'assets/css/bundle.min.css'), 'utf8');

const inlineHandlers = html.match(/\son(?:click|submit|change|input)=/gi) || [];
const requiredIds = [
    'navbar', 'hamburger', 'mobileMenu', 'mobileSectionSwitcher', 'venturesTrack', 'venturesDots',
    'layoutGuide', 'layoutModeTabs', 'faqList', 'faqFilters', 'shortlistBackdrop', 'shortlistFab',
    'mobileShortlistBtn', 'contactForm', 'galleryGrid', 'galleryLightbox'
];
const missingIds = requiredIds.filter(id => !html.includes(`id="${id}"`));

const openBraces = (cssBundle.match(/\{/g) || []).length;
const closeBraces = (cssBundle.match(/\}/g) || []).length;

console.log({
    inlineHandlersCount: inlineHandlers.length,
    missingIds,
    cssOpenBraces: openBraces,
    cssCloseBraces: closeBraces,
    jsHasShortlist: js.includes('renderShortlistUI'),
    jsHasFaq: js.includes('faqFilters'),
    jsHasLayoutGuide: js.includes('layoutModeTabs')
});

if (inlineHandlers.length > 0 || missingIds.length > 0 || openBraces === 0 || openBraces !== closeBraces) {
    process.exit(1);
}
