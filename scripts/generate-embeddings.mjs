/**
 * Generate vector embeddings for all site content at build time.
 *
 * Reads the Eleventy build output, extracts text from pages with
 * `data-pagefind-body`, generates embeddings with MiniLM-L6-v2
 * via Transformers.js, and writes build/semantic-search/vectors.json.
 *
 * Run after `yarn eleventy` (which also runs Pagefind).
 *
 * The browser fetches the model directly from HuggingFace at query time;
 * Transformers.js handles caching via the Cache API.
 *
 * To update the model:
 *   1. Change MODEL_NAME below AND MODEL_ID in src/site/semantic-search.js
 *   2. Run `yarn build` to regenerate embeddings
 *   3. Both build-time and browser-side must use the same model
 *   4. Browse https://huggingface.co/models?library=transformers.js&sort=trending
 *      for compatible models (look for ONNX exports with sentence-transformers)
 */

import { pipeline, env } from '@huggingface/transformers';
import { readFileSync, writeFileSync, mkdirSync, statSync } from 'fs';
import { join, relative } from 'path';
import { findHtmlFiles } from './lib/find-html-files.mjs';

// Cache downloaded model files in a stable, repo-local directory so CI can
// restore them between builds (see actions/cache in build-and-deploy.yml).
// Without this, the model re-downloads from HuggingFace on every build.
env.cacheDir = '.cache/transformers';

const BUILD_DIR = 'build';
const OUTPUT_DIR = join(BUILD_DIR, 'semantic-search');
const OUTPUT_FILE = join(OUTPUT_DIR, 'vectors.json');
const MODEL_NAME = 'Xenova/all-MiniLM-L6-v2';

// Paths to skip (not real content pages)
const SKIP_PATTERNS = [
  /\/social\//,
  /\/node\//,
  // Both forms: these patterns were written when every URL was rewritten to a
  // trailing-slash directory. 404.html keeps its extension now.
  /\/404(\/|\.html$)/,
  /\/search\//,
  /\/sitemap/,
  /\/robots/,
  /\/feed/,
  /\/style-guide\//,
  /\/pagefind\//,
  /\/semantic-search\//,
  /\/css\//,
  /\/img\//,
  /\/assets\//,
];

/**
 * Extract text content from HTML, stripping tags.
 */
/**
 * Remove any element carrying data-pagefind-ignore, with its contents.
 *
 * That attribute is the site's existing "this is chrome, not content" marker:
 * Pagefind already honours it to keep navigation out of keyword search, and
 * the same regions must stay out of the embeddings for the same reason. One
 * marker, two consumers.
 *
 * This matters more than it looks. The "closest in meaning" list prints the
 * titles of related entries; embedding it fed the feature's own output back
 * into the model and those entries drifted closer together on every build.
 * Measured: link count went 116 to 173 with no writing changed, and settled at
 * a stable 85 once the chrome was excluded. The register timeline prints an
 * identical sentence on every page, which lifts baseline similarity across the
 * whole corpus.
 *
 * Written as a balanced-tag scan rather than a regex because these regions
 * nest (a <nav> containing an <ol> containing <li>), and a lazy regex would
 * stop at the first closing tag of any depth.
 */
function stripIgnoredRegions(html) {
  let out = String(html);
  const marker = /<([a-z][a-z0-9]*)\b[^>]*\bdata-pagefind-ignore\b[^>]*>/i;
  for (let guard = 0; guard < 200; guard += 1) {
    const m = marker.exec(out);
    if (!m) break;
    const tag = m[1].toLowerCase();
    const start = m.index;
    // Self-closing or void: drop just the tag.
    if (m[0].endsWith('/>')) {
      out = out.slice(0, start) + ' ' + out.slice(start + m[0].length);
      continue;
    }
    const scan = new RegExp(`<(/?)${tag}\\b[^>]*>`, 'gi');
    scan.lastIndex = start;
    let depth = 0;
    let end = -1;
    let hit;
    while ((hit = scan.exec(out)) !== null) {
      depth += hit[1] ? -1 : 1;
      if (depth === 0) { end = hit.index + hit[0].length; break; }
    }
    if (end === -1) {
      // Unbalanced: drop only the opening tag rather than the rest of the page.
      out = out.slice(0, start) + ' ' + out.slice(start + m[0].length);
      continue;
    }
    out = out.slice(0, start) + ' ' + out.slice(end);
  }
  return out;
}

const NAMED_ENTITIES = {
  amp: '&',
  lt: '<',
  gt: '>',
  quot: '"',
  apos: "'",
  nbsp: ' ',
  middot: '\u00b7',
  mdash: '\u2014',
  ndash: '\u2013',
  hellip: '\u2026',
  larr: '\u2190',
  rarr: '\u2192',
  lsquo: '\u2018',
  rsquo: '\u2019',
  ldquo: '\u201c',
  rdquo: '\u201d',
};

function decodeEntities(str) {
  return String(str).replace(/&(?:#(\d+)|#x([0-9a-f]+)|([a-z]+));/gi, (match, dec, hex, named) => {
    if (dec !== undefined) {
      const cp = Number(dec);
      return cp > 0 && cp <= 0x10ffff ? String.fromCodePoint(cp) : match;
    }
    if (hex !== undefined) {
      const cp = parseInt(hex, 16);
      return cp > 0 && cp <= 0x10ffff ? String.fromCodePoint(cp) : match;
    }
    const key = named.toLowerCase();
    return Object.hasOwn(NAMED_ENTITIES, key) ? NAMED_ENTITIES[key] : match;
  });
}

function stripTags(html) {
  return stripTagsInner(stripIgnoredRegions(html));
}

function stripTagsInner(html) {
  return decodeEntities(
    html
      .replace(/<script[\s\S]*?<\/script>/gi, '')
      .replace(/<style[\s\S]*?<\/style>/gi, '')
      .replace(/<[^>]+>/g, ' ')
  )
    .replace(/\s+/g, ' ')
    .trim();
}

/**
 * Extract a clean snippet from chunk text.
 * Trims a leading partial sentence (for overlap chunks that start mid-sentence),
 * then takes up to 200 chars and snaps to the last sentence end or space.
 */
function makeSnippet(text, isFirstChunk) {
  let s = text;
  // Non-first chunks start in the overlap zone — skip the leading partial sentence
  if (!isFirstChunk) {
    const firstSentenceEnd = s.search(/[.?!]\s/);
    if (firstSentenceEnd !== -1 && firstSentenceEnd < 100) {
      s = s.slice(firstSentenceEnd + 2);
    }
  }
  if (s.length <= 200) return s;
  // Snap to last sentence end within the 200-char window
  const window = s.slice(0, 200);
  const sentEnd = Math.max(
    window.lastIndexOf('. '),
    window.lastIndexOf('? '),
    window.lastIndexOf('! ')
  );
  if (sentEnd > 80) return s.slice(0, sentEnd + 1);
  // Fall back to last space
  const spaceIdx = window.lastIndexOf(' ');
  if (spaceIdx > 80) return s.slice(0, spaceIdx);
  return window;
}

/**
 * Split body text into overlapping chunks for embedding.
 * Each chunk is ~1000 chars with ~200-char overlap (stride 800).
 * Boundaries snap to sentence-ending punctuation when possible.
 */
function chunkText(bodyText) {
  if (bodyText.length < 1000) {
    return [{ text: bodyText, snippet: makeSnippet(bodyText, true) }];
  }

  const chunks = [];
  let start = 0;
  while (start < bodyText.length) {
    let end = start + 1000;

    if (end < bodyText.length) {
      // Try to snap to sentence boundary within a 100-char window before the target end
      const window = bodyText.slice(end - 100, end);
      const sentenceEnd = Math.max(
        window.lastIndexOf('. '),
        window.lastIndexOf('? '),
        window.lastIndexOf('! ')
      );
      if (sentenceEnd !== -1) {
        // +2 to include the punctuation and space
        end = end - 100 + sentenceEnd + 2;
      } else {
        // Fall back to nearest space
        const spaceIdx = window.lastIndexOf(' ');
        if (spaceIdx !== -1) {
          end = end - 100 + spaceIdx + 1;
        }
      }
    } else {
      end = bodyText.length;
    }

    const isFirst = start === 0;
    const text = bodyText.slice(start, end).trim();
    if (text.length > 0) {
      chunks.push({ text, snippet: makeSnippet(text, isFirst) });
    }

    start = start + 800;
    // Stop if we've captured the end
    if (end >= bodyText.length) break;
  }

  return chunks;
}

/**
 * Extract content from an HTML file.
 * Returns null if the page should be skipped.
 */
function extractContent(html) {
  // Must have data-pagefind-body to be indexable
  if (!html.includes('data-pagefind-body')) return null;

  // Extract title
  const titleMatch = html.match(/<title>([^<]*)<\/title>/i);
  let title = titleMatch ? decodeEntities(titleMatch[1]) : '';
  // Remove " | All about Ken Hawkins" suffix
  title = title.replace(/\s*\|\s*All about Ken Hawkins$/i, '').replace(/\s+/g, ' ').trim();

  // Extract description
  const descMatch = html.match(/<meta\s+name="description"\s+content="([^"]*)"/i);
  const description = descMatch ? decodeEntities(descMatch[1]).replace(/\s+/g, ' ').trim() : '';

  // Extract published date
  const dateMatch = html.match(/<meta\s+property="article:published_time"\s+content="([^"]*)"/i);
  const date = dateMatch ? dateMatch[1] : '';

  // Extract main content (data-pagefind-body)
  const mainMatch = html.match(/<main[^>]*data-pagefind-body[^>]*>([\s\S]*?)<\/main>/i);
  if (!mainMatch) return null;

  const mainHtml = mainMatch[1];

  // data-pagefind-ignore regions are removed inside stripTags, by the
  // balanced-tag scan in stripIgnoredRegions. There used to be a lazy regex
  // here doing the same job first, and it was actively harmful: it matched
  // from the opening marked tag to the FIRST closing tag of any depth, so on
  //   <aside data-pagefind-ignore><p>Written by</p><p>…bio…</p></aside>
  // it deleted `<aside …><p>Written by</p>` and left the bio behind with no
  // marker on it — which meant the balanced scan that runs next had nothing
  // to find and the text sailed through into the embeddings. Do not
  // reintroduce a regex here; nested markup is the normal case, not the edge.
  const bodyText = stripTags(mainHtml);

  // Skip pages with very little content
  if (bodyText.length < 50) return null;

  return { title, description, date, bodyText };
}

async function main() {
  console.log('Generating semantic search embeddings...');
  console.log(`Model: ${MODEL_NAME}`);

  // Find all HTML files
  const allFiles = findHtmlFiles(BUILD_DIR);
  console.log(`Found ${allFiles.length} HTML files in ${BUILD_DIR}/`);

  // Filter, extract content, and split into chunks
  const entries = [];
  let pageCount = 0;
  for (const file of allFiles) {
    // The URL must be the path the SITE uses, not a prettified guess. Older
    // posts have `.html` permalinks (/posts/foo.html), and rewriting those to
    // /posts/foo/ meant related.json was keyed on a URL that no page has:
    // related-semantic.njk looks up `page.url`, never matched for those 21
    // entries, and silently rendered nothing. It read as "no neighbours above
    // the floor" rather than as a bug.
    //
    // So: strip `index.html` to get a directory URL, and otherwise leave the
    // path exactly as it is on disk. Every derived URL is then a real file.
    const urlPath = '/' + relative(BUILD_DIR, file).replace(/index\.html$/, '');

    // Skip non-content paths
    if (SKIP_PATTERNS.some(p => p.test(urlPath))) continue;

    const html = readFileSync(file, 'utf-8');

    // A page marked noindex is saying it is not a destination. Honour that for
    // the site's own search as well as for crawlers, rather than maintaining a
    // second hand-written list of paths to skip. This is what keeps scratch
    // pages -- /stats/map-variants/, the image generator -- out of semantic
    // search results without anyone having to remember to add them.
    if (/<meta[^>]+name=["']robots["'][^>]*content=["'][^"']*noindex/i.test(html)) continue;

    const content = extractContent(html);
    if (!content) continue;

    pageCount++;
    const chunks = chunkText(content.bodyText);
    for (let ci = 0; ci < chunks.length; ci++) {
      const chunk = chunks[ci];
      // Chunk 0 gets title + description + body for maximum signal;
      // later chunks get title + body only (description would dilute).
      const embeddingInput = ci === 0
        ? content.title + ' ' + content.description + ' ' + chunk.text
        : content.title + ' ' + chunk.text;

      const entry = {
        url: urlPath,
        title: content.title,
        snippet: chunk.snippet,
        embeddingInput,
      };
      // Only chunk 0 carries teaser and date (used for display)
      if (ci === 0) {
        entry.teaser = content.description;
        entry.date = content.date;
      }
      entries.push(entry);
    }
  }

  console.log(`Extracted content from ${pageCount} pages (${entries.length} chunks)`);

  if (entries.length === 0) {
    console.warn('No content found to embed. Skipping.');
    return;
  }

  // Load model
  console.log('Loading embedding model (this may download on first run)...');
  const extractor = await pipeline('feature-extraction', MODEL_NAME, {
    dtype: 'q8',
  });

  // Generate embeddings
  console.log('Generating embeddings...');
  const results = [];
  for (let i = 0; i < entries.length; i++) {
    const entry = entries[i];
    const output = await extractor(entry.embeddingInput, { pooling: 'mean', normalize: true });
    // Round to 4 decimal places — well within MiniLM's noise floor, reduces JSON size
    const embedding = Array.from(output.data).map(v => Math.round(v * 10000) / 10000);

    const chunk = {
      url: entry.url,
      title: entry.title,
      snippet: entry.snippet,
      embedding,
    };
    if (entry.teaser) chunk.teaser = entry.teaser;
    if (entry.date) chunk.date = entry.date;
    results.push(chunk);

    if ((i + 1) % 10 === 0 || i === entries.length - 1) {
      console.log(`  ${i + 1}/${entries.length} chunks embedded`);
    }
  }

  // Write output
  mkdirSync(OUTPUT_DIR, { recursive: true });
  const output = {
    model: MODEL_NAME,
    dimension: results[0].embedding.length,
    version: 2,
    chunks: results,
  };

  writeFileSync(OUTPUT_FILE, JSON.stringify(output));
  const fileSizeKB = Math.round(statSync(OUTPUT_FILE).size / 1024);
  console.log(`Wrote ${OUTPUT_FILE} (${fileSizeKB} KB, ${pageCount} pages, ${results.length} chunks, ${output.dimension} dimensions)`);
  // Model files for browser self-hosting are downloaded separately
  // via eleventy.after hook in eleventy.js (runs in both dev and production).
}

main().catch(err => {
  console.error('Embedding generation failed:', err);
  process.exit(1);
});
