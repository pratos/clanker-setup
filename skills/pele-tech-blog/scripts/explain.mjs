// Pele explainer: one question answered by a Mermaid figure the reader steps through (Pele draws it, pele-animate
// steps it), or by a decision compared option by option. Other skills import figure(), decisionReport(), pageParts();
// on its own it turns a spec into a standalone page in the blog shell's look.
// usage: bun explain.mjs spec.json out.html
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

export const PELE = '1.13.0';
export const PELE_ANIMATE = '0.19.1';
const here = dirname(fileURLToPath(import.meta.url));
const shell = readFileSync(join(here, '..', 'templates', 'blog-shell.html'), 'utf8');
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// Load a package from beside the caller or the working folder, else from a user cache. Never installs into a skill folder.
export async function load(name, version, from) {
  for (const base of [from, process.cwd()]) {
    try { return await import(pathToFileURL(Bun.resolveSync(name, base)).href); } catch {}
  }
  const cache = join(homedir(), '.cache', 'claude-skills-deps');
  mkdirSync(cache, { recursive: true });
  if (!existsSync(join(cache, 'package.json'))) writeFileSync(join(cache, 'package.json'), '{ "private": true }\n');
  if (!existsSync(join(cache, 'node_modules', name))) {
    const r = spawnSync('bun', ['add', `${name}@${version}`], { cwd: cache, stdio: 'ignore' });
    if (r.status !== 0) throw new Error(`could not install ${name}@${version} into ${cache}`);
  }
  return import(pathToFileURL(Bun.resolveSync(name, cache)).href);
}

// Diagram types whose step order a "%% pa:" comment can set (pele-animate docs/diagram-types.md).
const PINNABLE = /^\s*(flowchart|graph|stateDiagram|architecture-beta|C4Context|block-beta|classDiagram|erDiagram)\b/;

// A source with no "%% pa:" line gets one from the steps' focus lists, so step N shows what caption N talks about.
// A node keeps the first step that names it. Sources that set their own pins are left alone.
export function withPins(source, steps = []) {
  const src = String(source ?? '').replace(/\s+$/, '');
  if (/%%\s*pa:/.test(src) || !PINNABLE.test(src)) return src;
  const seen = new Set(), parts = [];
  steps.forEach((s, i) => {
    const ids = (s.focus ?? []).filter((id) => !seen.has(id) && !/^edge\d+$/.test(id));
    ids.forEach((id) => seen.add(id));
    if (ids.length) parts.push(`${parts.length + 1}=${ids.join(',')}`);
  });
  if (!parts.length) return src;
  const lines = src.split('\n');
  lines.splice(1, 0, `  %% pa: ${parts.join(' ')}`);
  return lines.join('\n');
}

let peleRender;
// Pele must accept the source; a syntax error stops the build with the line it is on.
export async function check(source, label) {
  peleRender ??= (await load('pele', PELE, here)).render;
  try { const r = peleRender(source); return { ok: true, type: r.type, width: r.width, height: r.height }; }
  catch (e) { return { ok: false, error: `${label}: ${e.code ?? e.message}${e.line ? ` at ${e.line}:${e.column}` : ''}${e.snippet ? `\n${e.snippet}` : ''}` }; }
}

const words = (s) => String(s ?? '').trim().split(/\s+/).filter(Boolean).length;
const HINT = 'Click the diagram to step · Space to play or pause · ←/→ keys · Maximize to zoom';

// One figure: the diagram, its captions as a numbered list, and the question as its title.
// spec: { question, diagram, steps: [{ caption, focus? }], tone?: "warn" }
export async function figure(spec, { label = 'figure', title } = {}) {
  const src = withPins(spec.diagram, spec.steps);
  const c = await check(src, label);
  if (!c.ok) throw new Error(c.error);
  const steps = spec.steps ?? [];
  const warnings = [];
  if (steps.length > 8) warnings.push(`${label}: ${steps.length} steps; split the figure at eight`);
  for (const s of steps) if (words(s.caption) > 20) warnings.push(`${label}: caption over 20 words: "${s.caption}"`);
  const html = `<figure class="diagram${spec.tone === 'warn' ? ' warn-tone' : ''}" id="fig-${esc(label)}">
  <pre class="mermaid">${esc(src)}</pre>
  ${steps.length ? `<ol class="fig-steps">${steps.map((s) => `<li>${esc(s.caption)}</li>`).join('')}</ol>` : ''}
  <figcaption><span><strong>${esc(title ?? spec.question ?? label)}</strong></span><span class="hint">${HINT}</span></figcaption>
</figure>`;
  return { html, warnings };
}

// A decision: the options side by side on the same rows, then each option's own diagram, opened on demand.
// spec: { question, axes: [{ key, label }], options: [{ id, label, summary, diagram, tried, axes: { key: text } }],
//         decision?: { optionId, by: { name }, at } }
export async function decisionReport(spec, { label = 'decision' } = {}) {
  const options = spec.options ?? [], axes = spec.axes ?? [];
  const chosen = spec.decision?.optionId;
  const warnings = [];
  const head = `<tr><th scope="col">Compared on</th>${options.map((o) => `<th scope="col">${esc(o.label)}${o.id === chosen ? ' · chosen' : ''}</th>`).join('')}</tr>`;
  const row = (name, cell) => `<tr><th scope="row">${esc(name)}</th>${options.map((o) => `<td>${cell(o)}</td>`).join('')}</tr>`;
  const rows = [
    options.some((o) => o.summary) ? row('In one line', (o) => esc(o.summary ?? '')) : '',
    ...axes.map((a) => row(a.label, (o) => esc(o.axes?.[a.key] ?? ''))),
    row('Tried', (o) => (o.tried ? esc(o.tried.summary ?? `${o.tried.kind ?? 'tried'} ${o.tried.ref ?? ''}`) : 'Not explored yet')),
  ].join('');
  const figs = [];
  for (const o of options) {
    if (!o.diagram) continue;
    const f = await figure({ question: `How “${o.label}” works`, diagram: o.diagram, steps: (spec.steps ?? []).filter((s) => s.option === o.id) }, { label: `${label}-${o.id}` });
    warnings.push(...f.warnings);
    figs.push(`<details class="appendix option-figure"><summary>How “${esc(o.label)}” works</summary><div class="appendix-body">${f.html}</div></details>`);
  }
  const html = `<div class="decision-report" id="report-${esc(label)}">
  <div class="table-frame"><table class="compare"><thead>${head}</thead><tbody>${rows}</tbody></table></div>
  ${figs.join('\n  ')}
  ${spec.decision ? `<p class="decided">Chosen by ${esc(spec.decision.by?.name ?? 'unknown')}${spec.decision.at ? ` on ${esc(spec.decision.at)}` : ''}.</p>` : ''}
</div>`;
  return { html, warnings };
}

export async function explain(spec, opts) {
  return spec.kind === 'decision-report' || spec.options ? decisionReport(spec, opts) : figure(spec, opts);
}

// What a host page needs around the figures: the stylesheet link, the figure rules lifted from the blog shell (so
// there is one source for them), and the script that mounts every <pre class="mermaid"> and adds Maximize.
// The host page defines the shell's colour variables: --bg --surface --paper --border --border-strong --ink --ink-2
// --ink-3 --accent --accent-soft --danger --danger-soft --font-body --font-mono.
export function pageParts({ iconCategories = [] } = {}) {
  const style = shell.slice(shell.indexOf('<style>') + 7, shell.indexOf('</style>'));
  const rules = style.split('\n').map((l) => l.trim())
    .filter((l) => /^(figure\.diagram|pre\.mermaid|figcaption|\.table-frame|details\.appendix)/.test(l))
    .map((l) => l.replace(/^figcaption/, 'figure.diagram figcaption'));
  const css = `${rules.join('\n')}
figure.diagram .fig-steps { margin: 14px 0 0; padding-left: 22px; font-size: 14px; line-height: 1.5; color: var(--ink-2); }
figure.diagram .fig-steps li { margin-bottom: 4px; }
.decision-report table.compare { width: 100%; border-collapse: collapse; font-size: 14px; min-width: 560px; }
.decision-report table.compare th, .decision-report table.compare td { text-align: left; vertical-align: top; padding: 11px 12px; border-bottom: 1px solid var(--border); }
.decision-report table.compare thead th { font-size: 12.5px; font-weight: 600; color: var(--ink-2); }
.decision-report table.compare tbody th { font-weight: 600; color: var(--ink-2); white-space: nowrap; }
.decision-report table.compare tr:last-child > * { border-bottom: none; }
.decision-report .decided { font-size: 13.5px; color: var(--ink-3); }
.decision-report details.appendix figure.diagram { border: none; padding: 0; margin: 0; background: none; }`;
  const maximize = shell.slice(shell.indexOf('function initDiagramMaximize()'), shell.lastIndexOf('</script>'));
  if (!maximize.startsWith('function initDiagramMaximize')) throw new Error('blog-shell.html no longer holds initDiagramMaximize');
  const PA = `https://cdn.jsdelivr.net/npm/pele-animate@${PELE_ANIMATE}`;
  const script = `<script type="module">
  // Figures inside a closed <details> are mounted when it opens, so Pele lays them out at their real width.
  const PA = '${PA}';
  try {
    const [{ mount }, { watch, prepare }, { icons }] = await Promise.all([
      import('https://cdn.jsdelivr.net/npm/pele@${PELE}/+esm'), import(PA + '/pele-animate.js'), import(PA + '/glyphs.js')${iconCategories.map((c) => `,\n      import(PA + '/tabler/${c}.js')`).join('')}
    ]);
    const go = (el) => {
      if (el.dataset.mounted) return;
      el.dataset.mounted = '1';
      const src = el.textContent || '';
      mount(el, prepare(src), { icons });
      watch(el, src, { interval: 1350, hold: 2600 });
    };
    const visible = (el) => !el.closest('details:not([open])');
    for (const el of document.querySelectorAll('pre.mermaid')) if (visible(el)) go(el);
    document.addEventListener('toggle', (e) => {
      if (e.target.open) for (const el of e.target.querySelectorAll('pre.mermaid')) if (visible(el)) go(el);
    }, true);
  } catch (err) { console.warn('Pele mount skipped:', err); }
  initDiagramMaximize();
  ${maximize}
</script>`;
  // The shell's font links (Newsreader, IBM Plex Sans, JetBrains Mono) and pele-animate's stylesheet.
  const links = shell.split('\n').filter((l) => /<link [^>]*fonts\.(googleapis|gstatic)/.test(l)).map((l) => l.trim()).join('\n')
    + `\n<link rel="stylesheet" href="${PA}/pele-animate.css">`;
  return { links, css, script };
}

// ---------- standalone page ----------
if (import.meta.main) {
  const [specPath, outPath] = process.argv.slice(2);
  if (!specPath || !outPath) { console.error('usage: bun explain.mjs spec.json out.html'); process.exit(2); }
  const spec = JSON.parse(readFileSync(specPath, 'utf8'));
  let built;
  try { built = await explain(spec, { label: 'main' }); } catch (e) { console.error(`✗ ${e.message}`); process.exit(1); }
  for (const w of built.warnings) console.warn(`! ${w}`);
  const { script } = pageParts({ iconCategories: spec.icons ?? [] });
  const head = shell.slice(0, shell.indexOf('<body>'))
    .replace(/<title>[^<]*<\/title>/, `<title>${esc(spec.question)}</title>`)
    .replace(/<meta name="claude:search"[^>]*>/, `<meta name="claude:search" content="${esc(spec.search ?? spec.question)}" />`)
    .replace('</style>', `figure.diagram .fig-steps { margin: 14px 0 0; padding-left: 22px; font-size: 14px; line-height: 1.5; color: var(--ink-2); }
    .decision-report details.appendix figure.diagram { border: none; padding: 0; margin: 0; background: none; }
    .decision-report .decided { font-size: 13.5px; color: var(--ink-3); }\n  </style>`);
  const theme = shell.slice(shell.indexOf('<script>\n    // Theme:'), shell.indexOf('</script>', shell.indexOf('// Theme:')) + 9);
  const meta = spec.meta ? [spec.meta.builtBy, spec.meta.builtAt, spec.meta.source].filter(Boolean).map(esc).join(' · ') : '';
  writeFileSync(outPath, `${head}<body>
  <div class="shell">
    <nav class="topbar" aria-label="Page"><span>${esc(spec.kind ?? 'explainer')}</span><button class="theme-btn" id="themeToggle" type="button">Dark mode</button></nav>
    <header class="article-head"><h1>${esc(spec.question)}</h1>${spec.deck ? `<p class="deck">${esc(spec.deck)}</p>` : ''}${meta ? `<div class="byline"><span>${meta}</span></div>` : ''}</header>
    <article>${built.html}</article>
  </div>
  ${theme}
  ${script}
</body>
</html>
`);
  console.log(`✓ ${spec.kind ?? 'figure'} → ${outPath}${built.warnings.length ? ` (${built.warnings.length} warnings)` : ''}`);
}
