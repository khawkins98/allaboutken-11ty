/**
 * Check blog post prose for common "clever LLM" habits and drift from Ken's
 * plain, practitioner-to-practitioner voice.
 *
 * Usage:
 *   node scripts/check-prose.mjs [options] [file ...]
 *
 * Options:
 *   --strict   Exit with status 1 if any file triggers warnings
 *   --all      Check every non-draft, non-deprecated post under src/site/posts/
 *
 * Defaults to --all when no file paths are given.
 */

import { readdirSync, readFileSync } from 'fs';
import { join, relative } from 'path';

const POSTS_DIR = 'src/site/posts';

const WATCHLIST = [
  { label: 'lovely', regex: /\blovely\b/gi },
  { label: 'quite <word>', regex: /\bquite\s+[a-z]+/gi },
  { label: 'rather (not "rather than")', regex: /\brather(?!\s+than)\b/gi },
  { label: 'fairly', regex: /\bfairly\b/gi },
  { label: 'awfully', regex: /\bawfully\b/gi },
  { label: 'put paid to', regex: /\bput paid to\b/gi },
  { label: 'saved me the bother', regex: /\bsaved me the bother\b/gi },
  { label: "Here's a test", regex: /\bhere['’]s a (?:slightly mean )?test\b/gi },
  { label: 'obviously', regex: /\bobviously\b/gi },
  { label: 'clearly', regex: /\bclearly\b/gi },
  { label: 'Naturally,', regex: /(?:^|[.!?]\s+)naturally,/gi },
  { label: 'particularly like(d)', regex: /\bparticularly liked?\b/gi },
  { label: 'I still owe', regex: /\bi still owe\b/gi },
  { label: 'delve', regex: /\bdelve\b/gi },
  { label: 'tapestry', regex: /\btapestry\b/gi },
];

function preserveNewlines(match) {
  return match.replace(/[^\n]/g, '');
}

function parseTags(raw) {
  const tags = [];
  const lines = raw.split(/\r?\n/);
  for (let i = 0; i < lines.length; i += 1) {
    const match = lines[i].match(/^tags:\s*(.*)$/);
    if (!match) continue;
    const rest = match[1].trim();
    if (rest.startsWith('[') && rest.endsWith(']')) {
      rest
        .slice(1, -1)
        .split(',')
        .map((s) => s.trim().replace(/^['"]|['"]$/g, ''))
        .filter(Boolean)
        .forEach((t) => tags.push(t));
    } else if (rest) {
      tags.push(rest.replace(/^['"]|['"]$/g, ''));
    } else {
      for (let j = i + 1; j < lines.length; j += 1) {
        const item = lines[j].match(/^\s*-\s*(.+?)\s*$/);
        if (!item) break;
        tags.push(item[1].replace(/^['"]|['"]$/g, ''));
      }
    }
    break;
  }
  return tags;
}

function parseFrontmatter(source) {
  const normalized = source.replace(/^\uFEFF/, '');
  const fmMatch = normalized.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/);
  if (!fmMatch) {
    return { meta: {}, body: normalized, bodyOffsetLines: 0 };
  }
  const raw = fmMatch[1];
  const statusMatch = raw.match(/^kens_status:\s*['"]?([a-z_]+)['"]?\s*$/m);
  const layoutMatch = raw.match(/^layout:\s*(.+)$/m);
  const tags = parseTags(raw);
  const isImpactStory = tags.includes('impact-stories');
  const isDigesting = tags.includes('digesting');
  return {
    meta: {
      kensStatus: statusMatch ? statusMatch[1].trim() : null,
      layout: layoutMatch ? layoutMatch[1].trim() : '',
      isImpactStory,
      isDigesting,
    },
    body: normalized.slice(fmMatch[0].length),
    bodyOffsetLines: fmMatch[0].split(/\r?\n/).length - 1,
  };
}

// Intentionally excludes interactive macro calls (`{{ ... }}`), `<figure>`, and
// `<table>` blocks so essay length thresholds measure body prose only.
function stripNonProse(body) {
  return body
    // Nunjucks comments
    .replace(/\{#[\s\S]*?#\}/g, preserveNewlines)
    // Style and script blocks
    .replace(/<style\b[\s\S]*?<\/style>/gi, preserveNewlines)
    .replace(/<script\b[\s\S]*?<\/script>/gi, preserveNewlines)
    // Fenced code blocks
    .replace(/```[\s\S]*?```/g, preserveNewlines)
    // Multi-line Nunjucks calls / macro blocks (keep single-line text outside tags)
    .replace(/\{\{[\s\S]*?\}\}/g, preserveNewlines)
    .replace(/\{%[\s\S]*?%\}/g, preserveNewlines)
    // Strip figures and HTML tables with a block sentinel so captions/cells
    // don't inflate prose word counts or merge neighbouring paragraphs
    .replace(/<figure\b[\s\S]*?<\/figure>/gi, (m) => `[[BLOCK]]${preserveNewlines(m)}`)
    .replace(/<table\b[\s\S]*?<\/table>/gi, (m) => `[[BLOCK]]${preserveNewlines(m)}`)
    // HTML comments
    .replace(/<!--[\s\S]*?-->/g, preserveNewlines)
    // HTML tags
    .replace(/<[^>]+>/g, preserveNewlines)
    // Inline code (avoids CLI flags like --shared-directory or identifiers)
    .replace(/`[^`\n]+`/g, 'CODE')
    // Markdown link targets (keep link label text)
    .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1');
}

function countWords(text) {
  const cleaned = text
    .replace(/\[\[BLOCK\]\]/g, ' ')
    .replace(/^#{1,6}\s+/gm, '')
    .replace(/\|/g, ' ')
    .replace(/[*_>~]/g, ' ')
    .replace(/&\w+;/g, ' ');
  const tokens = cleaned.match(/[A-Za-z0-9’'-]+/g) || [];
  return tokens.filter((t) => /[A-Za-z0-9]/.test(t)).length;
}

function isProseParagraph(block) {
  const trimmed = block.trim();
  if (!trimmed) return false;
  const firstLine = trimmed.split(/\r?\n/)[0].trim();
  if (/^#{1,6}\s/.test(firstLine)) return false;
  if (/^[-*+]\s/.test(firstLine)) return false;
  if (/^\d+\.\s/.test(firstLine)) return false;
  if (/^>/.test(firstLine)) return false;
  if (/^\|/.test(firstLine)) return false;
  if (/^[-*_]{3,}$/.test(firstLine)) return false;
  if (/^\[\[BLOCK\]\]$/.test(trimmed) || trimmed.includes('[[BLOCK]]')) return false;
  if (/^CODE$/.test(trimmed)) return false;
  return countWords(trimmed) >= 3;
}

function countSentences(paragraph) {
  const flat = paragraph.replace(/\s+/g, ' ').trim();
  // Remove common abbreviations that shouldn't split sentences
  const safe = flat
    .replace(/\b(e\.g|i\.e|vs|Dr|Mr|Mrs|Ms|St)\./gi, '$1')
    .replace(/\b\d+\.\d+\b/g, (m) => m.replace('.', ''));
  const matches = safe.match(/[.!?]+(?:["”’)\]]*)(?=\s|$)/g);
  return matches ? matches.length : 1;
}

function analyzeFile(filePath) {
  const source = readFileSync(filePath, 'utf-8');
  const { meta, body, bodyOffsetLines } = parseFrontmatter(source);
  const prose = stripNonProse(body);
  const lines = prose.split(/\r?\n/);
  const warnings = [];

  const wordCount = countWords(prose);
  if (!meta.isDigesting) {
    if (wordCount > 2500) {
      warnings.push(`Word count ${wordCount} exceeds 2,500 ceiling for blog posts`);
    } else if (wordCount > 2000) {
      warnings.push(`Word count ${wordCount} is above 2,000 (confirm it earns the length or split)`);
    }
  } else if (wordCount > 500) {
    warnings.push(`Digest word count ${wordCount} exceeds 500`);
  }

  // Headings (H2/H3)
  let headingCount = 0;
  const questionHeadings = [];
  for (let i = 0; i < lines.length; i += 1) {
    const m = lines[i].match(/^#{2,3}\s+(.+?)\s*$/);
    if (!m) continue;
    headingCount += 1;
    if (m[1].endsWith('?')) {
      questionHeadings.push({ line: bodyOffsetLines + i + 1, text: m[1] });
    }
  }
  if (!meta.isImpactStory && headingCount > 0) {
    const ratio = questionHeadings.length / headingCount;
    if (questionHeadings.length > 3 || ratio > 0.3) {
      warnings.push(
        `Question headings: ${questionHeadings.length}/${headingCount} (${Math.round(ratio * 100)}%) — ${questionHeadings
          .map((h) => `L${h.line} "${h.text}"`)
          .join(', ')}`
      );
    }
  }

  // Inline rhetorical `?` density (exclude headings and markdown quotes)
  let inlineQuestions = 0;
  for (let i = 0; i < lines.length; i += 1) {
    const line = lines[i].trim();
    if (/^#{1,6}\s/.test(line) || /^>/.test(line) || !line) continue;
    const matches = line.match(/\?/g);
    if (matches) inlineQuestions += matches.length;
  }
  const qPer1k = wordCount > 0 ? (inlineQuestions / wordCount) * 1000 : 0;
  if (wordCount >= 400 && inlineQuestions >= 2 && qPer1k > 4) {
    warnings.push(
      `Inline question density: ${inlineQuestions} in ${wordCount} words (${qPer1k.toFixed(1)} per 1,000; threshold 4.0)`
    );
  }

  // Faux-arch / LLM-tic watchlist (skip blockquotes so direct quotes aren't penalized)
  const ticHits = [];
  for (let i = 0; i < lines.length; i += 1) {
    const line = lines[i];
    if (/^\s*>/.test(line)) continue;
    for (const entry of WATCHLIST) {
      entry.regex.lastIndex = 0;
      let match;
      while ((match = entry.regex.exec(line)) !== null) {
        ticHits.push({ line: bodyOffsetLines + i + 1, label: entry.label, text: match[0] });
      }
    }
  }
  if (ticHits.length > 0) {
    const summary = ticHits.map((h) => `L${h.line} "${h.text}"`).join(', ');
    warnings.push(`Watchlist hits (${ticHits.length}): ${summary}`);
  }

  // Em dashes (`--` or `—`), excluding markdown table dividers and horizontal rules
  const emDashes = [];
  for (let i = 0; i < lines.length; i += 1) {
    const line = lines[i];
    const trimmed = line.trim();
    if (/^\s*>/.test(line)) continue;
    if (/^\|[\s:|-]+\|$/.test(trimmed)) continue;
    if (/^-{3,}$/.test(trimmed)) continue;
    // Match `—` or spaced ` -- ` (source convention for em dash)
    const regex = /—|(?<=\s)--(?=\s|$)/g;
    let match;
    while ((match = regex.exec(line)) !== null) {
      emDashes.push({ line: bodyOffsetLines + i + 1, text: match[0] });
    }
  }
  const emLimit = meta.isDigesting ? 1 : 2;
  if (emDashes.length > emLimit) {
    warnings.push(
      `Em dashes: ${emDashes.length} (limit ${emLimit}) — lines ${emDashes.map((e) => `L${e.line}`).join(', ')}`
    );
  }

  // Staccato 1-sentence paragraph streaks (4+ consecutive)
  const streaks = [];
  let currentStreak = [];
  const paragraphs = [];
  let blockStart = -1;
  let blockLines = [];
  for (let i = 0; i < lines.length; i += 1) {
    if (lines[i].trim() === '') {
      if (blockLines.length > 0) {
        paragraphs.push({
          startLine: bodyOffsetLines + blockStart + 1,
          text: blockLines.join('\n'),
        });
        blockStart = -1;
        blockLines = [];
      }
    } else {
      if (blockStart === -1) blockStart = i;
      blockLines.push(lines[i]);
    }
  }
  if (blockLines.length > 0) {
    paragraphs.push({
      startLine: bodyOffsetLines + blockStart + 1,
      text: blockLines.join('\n'),
    });
  }
  for (const para of paragraphs) {
    if (isProseParagraph(para.text) && countSentences(para.text) === 1) {
      currentStreak.push({ line: para.startLine, preview: para.text.trim().slice(0, 50) });
    } else {
      if (currentStreak.length >= 4) streaks.push([...currentStreak]);
      currentStreak = [];
    }
  }
  if (currentStreak.length >= 4) streaks.push(currentStreak);
  for (const s of streaks) {
    warnings.push(
      `Staccato 1-sentence paragraph streak: ${s.length} in a row starting at L${s[0].line} ("${s[0].preview}...")`
    );
  }

  return {
    file: relative(process.cwd(), filePath) || filePath,
    meta,
    wordCount,
    headingCount,
    questionHeadings: questionHeadings.length,
    inlineQuestions,
    qPer1k,
    ticHits: ticHits.length,
    emDashes: emDashes.length,
    streaks: streaks.length,
    warnings,
  };
}

function main() {
  const args = process.argv.slice(2);
  const knownFlags = new Set(['--strict', '--all']);
  const unknownFlags = args.filter((a) => a.startsWith('--') && !knownFlags.has(a));
  if (unknownFlags.length > 0) {
    console.error(`Unknown option(s): ${unknownFlags.join(', ')}`);
    process.exit(2);
  }
  const strict = args.includes('--strict');
  const fileArgs = args.filter((a) => !a.startsWith('--'));

  let files = [];
  if (fileArgs.length > 0 && !args.includes('--all')) {
    files = fileArgs;
  } else {
    files = readdirSync(POSTS_DIR)
      .filter((name) => /\.(njk|md)$/.test(name))
      .sort()
      .map((name) => join(POSTS_DIR, name))
      .filter((p) => {
        const { meta } = parseFrontmatter(readFileSync(p, 'utf-8'));
        return !['draft', 'final_draft', 'deprecated'].includes(meta.kensStatus);
      });
  }

  let warnedFiles = 0;
  for (const file of files) {
    const res = analyzeFile(file);
    const status = res.warnings.length ? '⚠️ ' : '✅';
    console.log(
      `${status} ${res.file} — ${res.wordCount}w | ?headings ${res.questionHeadings}/${res.headingCount} | inline? ${res.inlineQuestions} (${res.qPer1k.toFixed(1)}/1k) | tics ${res.ticHits} | em— ${res.emDashes} | streaks ${res.streaks}`
    );
    for (const w of res.warnings) {
      console.log(`   - ${w}`);
    }
    if (res.warnings.length) warnedFiles += 1;
  }

  if (warnedFiles > 0) {
    console.log(`\n${warnedFiles} of ${files.length} file(s) triggered prose warnings.`);
    if (strict) process.exit(1);
  } else {
    console.log(`\n✅ All ${files.length} file(s) clean.`);
  }
}

main();
