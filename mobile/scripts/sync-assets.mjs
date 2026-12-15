#!/usr/bin/env node
// Copies the model labels and the disease guidance from the repo root into
// mobile/assets/data and writes a version manifest. Never edits the sources.
//
//   node scripts/sync-assets.mjs          copy + validate + write manifest
//   node scripts/sync-assets.mjs --check  fail if mobile/assets is out of date (CI)
//
// The on-device model itself is built by scripts/export_mobile_model.py.
import { createHash } from 'node:crypto';
import { execSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const MOBILE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const ROOT = path.resolve(MOBILE, '..');
const SOURCES = {
  labels: path.join(ROOT, 'models/leafwise-24/labels.json'),
  knowledge: path.join(ROOT, 'data/disease_info.json'),
};
const OUT = path.join(MOBILE, 'assets/data');
const MODEL_MANIFEST = path.join(MOBILE, 'assets/model/model-manifest.json');
const REQUIRED = ['plant', 'condition', 'summary', 'common_signs', 'recommended_actions', 'photo_advice', 'disclaimer'];
const check = process.argv.includes('--check');

const sha = (buf) => createHash('sha256').update(buf).digest('hex');
const fail = (msg) => {
  console.error('sync-assets: ' + msg);
  process.exit(1);
};

const labelsRaw = fs.readFileSync(SOURCES.labels);
const kbRaw = fs.readFileSync(SOURCES.knowledge);
const classes = JSON.parse(labelsRaw).classes;
const kb = JSON.parse(kbRaw);
if (!Array.isArray(classes) || !classes.length) fail('models/leafwise-24/labels.json has no "classes" list');

const missing = classes.filter((c) => !(c in kb));
const extra = Object.keys(kb).filter((k) => !classes.includes(k));
const incomplete = Object.entries(kb)
  .filter(([, e]) => REQUIRED.some((f) => e[f] === undefined || (Array.isArray(e[f]) && !e[f].length) || e[f] === ''))
  .map(([k]) => k);
if (missing.length || extra.length || incomplete.length) {
  fail(
    'labels and disease_info.json do not match.' +
      (missing.length ? '\n  no guidance for: ' + missing.join(', ') : '') +
      (extra.length ? '\n  guidance for unknown labels: ' + extra.join(', ') : '') +
      (incomplete.length ? '\n  incomplete entries: ' + incomplete.join(', ') : ''),
  );
}

let model = null;
if (fs.existsSync(MODEL_MANIFEST)) {
  model = JSON.parse(fs.readFileSync(MODEL_MANIFEST, 'utf8'));
  if (model.labels_sha256 !== sha(labelsRaw)) {
    fail('assets/model was built from a different labels.json. Run scripts/export_mobile_model.py again.');
  }
  if (model.num_classes !== classes.length) fail('model class count does not match labels.json');
} else {
  fail('assets/model/model-manifest.json is missing. Run scripts/export_mobile_model.py first.');
}

let commit = 'unknown';
try {
  commit = execSync('git log -1 --format=%H -- models/leafwise-24/labels.json data/disease_info.json', { cwd: ROOT }).toString().trim() || 'unknown';
} catch {}

const manifest = {
  generatedBy: 'mobile/scripts/sync-assets.mjs',
  sourceCommit: commit,
  numClasses: classes.length,
  labelsSha256: sha(labelsRaw),
  knowledgeSha256: sha(kbRaw),
  model: { file: model.file, sha256: model.sha256, weights: model.weights, sourceSha256: model.source_sha256 },
};

const outputs = {
  'labels.json': labelsRaw,
  'disease_info.json': kbRaw,
  'manifest.json': Buffer.from(JSON.stringify(manifest, null, 2) + '\n'),
};

if (check) {
  const stale = Object.entries(outputs).filter(([name, buf]) => {
    const p = path.join(OUT, name);
    if (!fs.existsSync(p)) return true;
    const cur = fs.readFileSync(p);
    if (name === 'manifest.json') {
      const a = JSON.parse(cur);
      const b = JSON.parse(buf);
      delete a.sourceCommit;
      delete b.sourceCommit;
      return JSON.stringify(a) !== JSON.stringify(b);
    }
    return !cur.equals(buf);
  });
  if (stale.length) fail('out of date: ' + stale.map(([n]) => 'assets/data/' + n).join(', ') + '. Run npm run sync.');
  console.log('sync-assets: assets are up to date (' + classes.length + ' classes)');
} else {
  fs.mkdirSync(OUT, { recursive: true });
  for (const [name, buf] of Object.entries(outputs)) fs.writeFileSync(path.join(OUT, name), buf);
  console.log('sync-assets: wrote assets/data for ' + classes.length + ' classes');
}
