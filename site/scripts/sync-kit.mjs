// Copies the design kit from the repository root into the site before every dev or build run,
// so the site always shows the real masters and never a hand-maintained copy of them.
//
//   logo/ icons/ fonts/ tokens/ mascot/ screenshots/ examples/  ->  public/kit/...  (served for preview and download)
//   brand/logo-masters.png, brand/guidelines/png/      ->  public/kit/brand/  (guidelines only once they exist)
//   logo/*.svg, tokens/tokens.json                     ->  src/assets/kit/   (header logo, hero art, colours)
//   docs/*.md                                          ->  src/content/docs/specs/  (rendered spec pages)
//
// Every destination is generated and git-ignored. Edit the sources at the repository root.
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const site = join(dirname(fileURLToPath(import.meta.url)), '..');
const root = join(site, '..');
const kit = join(site, 'public', 'kit');
const assets = join(site, 'src', 'assets', 'kit');
const specs = join(site, 'src', 'content', 'docs', 'specs');
const repo = 'https://github.com/Nobody-Builds/Nobody-Builds-Design-System';
const base = '/Nobody-Builds-Design-System';

for (const dir of [kit, assets, specs]) {
  rmSync(dir, { recursive: true, force: true });
  mkdirSync(dir, { recursive: true });
}

for (const folder of ['logo', 'icons', 'fonts', 'tokens', 'mascot', 'screenshots', 'examples']) {
  cpSync(join(root, folder), join(kit, folder), { recursive: true });
}
cpSync(join(root, 'brand', 'logo-masters.png'), join(kit, 'brand', 'logo-masters.png'));
// The brand guidelines pages and PDF don't exist yet; pick them up automatically once they're added.
if (existsSync(join(root, 'brand', 'guidelines', 'png'))) {
  cpSync(join(root, 'brand', 'guidelines', 'png'), join(kit, 'brand', 'guidelines'), { recursive: true });
}
for (const file of readdirSync(join(root, 'brand')).filter((f) => f.endsWith('.pdf'))) {
  cpSync(join(root, 'brand', file), join(kit, 'brand', file));
}

for (const file of readdirSync(join(root, 'logo')).filter((f) => f.endsWith('.svg'))) {
  cpSync(join(root, 'logo', file), join(assets, file));
}
cpSync(join(root, 'tokens', 'tokens.json'), join(assets, 'tokens.json'));

// Guide pages: the first "# Heading" becomes the page title; the rest is published as it is, with links between
// guides pointed at the site and links to other files pointed at the repository.
const specPages = [
  { file: 'current-rules.md', slug: 'current-rules', order: 1, label: 'Current rules' },
  { file: 'product-rules.md', slug: 'product-rules', order: 2, label: 'Product rules' },
  { file: 'ux-spec.md', slug: 'ux-patterns', order: 3, label: 'UX spec' },
  { file: 'ux-screens-longtail.md', slug: 'ux-long-tail-screens', order: 4, label: 'Small screens' },
  { file: 'components.md', slug: 'components', order: 5, label: 'Components' },
  { file: 'ui-brand-spec.md', slug: 'ui-brand-spec', order: 6, label: 'UI brand spec' },
  { file: 'logo-family.md', slug: 'logo-family', order: 7, label: 'Logo family' },
  { file: 'voice-and-content.md', slug: 'voice-and-content', order: 8, label: 'Voice and content' },
  { file: 'accessibility.md', slug: 'accessibility', order: 9, label: 'Accessibility' },
  { file: 'theming.md', slug: 'theming', order: 10, label: 'Theming' },
  { file: 'motion.md', slug: 'motion', order: 11, label: 'Motion' },
  { file: 'decisions.md', slug: 'decisions', order: 12, label: 'Decisions' },
  { file: 'delivery.md', slug: 'delivery', order: 13, label: 'Delivery' },
  { file: 'changelog.md', slug: 'changelog', order: 14, label: 'Changelog' },
  { file: 'compared-with-space-works.md', slug: 'compared-with-space-works', order: 15, label: 'Compared with Space Works' },
  { file: 'nobu.md', slug: 'nobu', order: 16, label: 'Nobu' },
];
const slugs = new Map(specPages.map((p) => [p.file, p.slug]));
const siteLinks = (text) =>
  text.replace(/\]\((?![a-z]+:|#)([^)#\s]+)(#[^)\s]*)?\)/g, (whole, path, hash = '') => {
    const target = path.replace(/^\.\//, '');
    if (slugs.has(target)) return `](/specs/${slugs.get(target)}/${hash})`;
    if (target.startsWith('../examples/')) return `](${base}/kit/${target.slice(3)}${hash})`;
    if (target.startsWith('../')) return `](${repo}/blob/main/${target.slice(3)}${hash})`;
    throw new Error(`Unknown link in docs: ${whole}`);
  });
for (const { file, slug, order, label } of specPages) {
  const source = readFileSync(join(root, 'docs', file), 'utf8').replace(/^﻿/, '');
  const match = source.match(/^#\s+(.+)\r?\n/);
  if (!match) throw new Error(`docs/${file} must start with a "# Title" line`);
  const title = match[1].trim().replace(/"/g, '\\"');
  const frontmatter = [
    '---',
    `title: "${title}"`,
    `sidebar: { order: ${order}, label: "${label}" }`,
    `editUrl: ${repo}/edit/main/docs/${file}`,
    '---',
    '',
    `:::note[Source]\nThis page is published from [\`docs/${file}\`](${repo}/blob/main/docs/${file}). Edit it there.\n:::`,
    '',
  ].join('\n');
  writeFileSync(join(specs, `${slug}.md`), frontmatter + siteLinks(source.slice(match[0].length)));
}

console.log('sync-kit: copied logo, icons, fonts, tokens, mascot, screenshots, logo masters, examples and guides');
