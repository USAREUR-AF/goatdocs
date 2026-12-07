// Renders LaTeX to KaTeX HTML+MathML for the crypto pages, so no page renders mathematics in the browser, and
// keeps the copy of KaTeX's stylesheet and fonts that the pages load from the site itself.
//
//   node render.mjs < formulas.json          formulas.json is [{"tex": "...", "display": false}, ...];
//                                            prints {"katex": version, "html": [...]} in the same order.
//   node render.mjs --vendor                 writes KaTeX's stylesheet, its woff2 fonts and its licence into
//                                            docs/goat/crypto-kit/katex/ (every font source but woff2 dropped).
//   node render.mjs --check a/math.json ...  fails when a stored rendering is not this KaTeX's output, or when
//                                            docs/goat/crypto-kit/katex/ is not what --vendor writes.
//
// docs/goat/crypto-kit/texmath.py calls the first form while a page's build.py writes the page; the pages
// workflow runs the third. Install once with: npm ci --prefix .github/pages/katex
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import katex from "katex";

const OPTIONS = { output: "htmlAndMathml", throwOnError: true, strict: "error", trust: false };
const HERE = dirname(fileURLToPath(import.meta.url));
const DIST = join(HERE, "node_modules", "katex", "dist");
const VENDOR = join(HERE, "..", "..", "..", "docs", "goat", "crypto-kit", "katex");

function render(tex, display) {
  return katex.renderToString(tex, { ...OPTIONS, displayMode: display });
}

// The files docs/goat/crypto-kit/katex/ must hold: name -> contents.
function vendored() {
  const files = new Map();
  const css = readFileSync(join(DIST, "katex.min.css"), "utf8")
    .replace(/,url\(fonts\/[^)]+\.woff\) format\("woff"\),url\(fonts\/[^)]+\.ttf\) format\("truetype"\)/g, "");
  if (/\.woff\)|\.ttf\)/.test(css)) throw new Error("katex.min.css: a font source other than woff2 is left");
  files.set("katex.min.css", Buffer.from(`/* KaTeX ${katex.version}, MIT licence (LICENSE); font sources trimmed to woff2 */\n${css}`));
  files.set("LICENSE", readFileSync(join(DIST, "..", "LICENSE")));
  for (const f of readdirSync(join(DIST, "fonts")).filter((n) => n.endsWith(".woff2")).sort()) {
    files.set(join("fonts", f), readFileSync(join(DIST, "fonts", f)));
  }
  return files;
}

const args = process.argv.slice(2);
if (args[0] === "--vendor") {
  mkdirSync(join(VENDOR, "fonts"), { recursive: true });
  for (const [name, data] of vendored()) writeFileSync(join(VENDOR, name), data);
  console.log(`docs/goat/crypto-kit/katex: KaTeX ${katex.version} stylesheet, fonts and licence written`);
} else if (args[0] === "--check") {
  let bad = 0;
  const want = vendored();
  for (const [name, data] of want) {
    const path = join(VENDOR, name);
    if (!existsSync(path) || !readFileSync(path).equals(data)) {
      console.error(`docs/goat/crypto-kit/katex/${name} is not KaTeX ${katex.version}'s: run node render.mjs --vendor`);
      bad += 1;
    }
  }
  const extra = readdirSync(join(VENDOR, "fonts")).filter((n) => !want.has(join("fonts", n)));
  for (const n of extra) {
    console.error(`docs/goat/crypto-kit/katex/fonts/${n} is not a KaTeX ${katex.version} woff2 font: remove it`);
    bad += 1;
  }
  for (const file of args.slice(1)) {
    const store = JSON.parse(readFileSync(file, "utf8"));
    if (store.katex !== katex.version) {
      console.error(`${file}: rendered with KaTeX ${store.katex}, this is ${katex.version}: run the page's build.py`);
      bad += 1;
      continue;
    }
    let mine = 0;
    for (const f of store.formulas) {
      if (render(f.tex, f.display) !== f.html) {
        console.error(`${file}: stored rendering differs for ${JSON.stringify(f.tex)}: run the page's build.py`);
        mine += 1;
      }
    }
    bad += mine;
    if (!mine) console.log(`${file}: ${store.formulas.length} formulas match KaTeX ${katex.version}`);
  }
  process.exit(bad ? 1 : 0);
} else {
  const items = JSON.parse(readFileSync(0, "utf8"));
  const out = { katex: katex.version, html: items.map((f) => render(f.tex, f.display)) };
  process.stdout.write(JSON.stringify(out));
}
