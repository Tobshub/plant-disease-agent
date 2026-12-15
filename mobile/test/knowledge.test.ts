import { FALLBACK_ENTRY, getEntry, splitLabel, validateCoverage, type KnowledgeBase } from '../src/core/knowledge';
import { readJson } from './helpers';

const labels = readJson<{ classes: string[] }>('assets/data/labels.json').classes;
const kb = readJson<KnowledgeBase>('assets/data/disease_info.json');
const rootLabels = readJson<{ classes: string[] }>('../models/labels.json').classes;
const rootKb = readJson<KnowledgeBase>('../data/disease_info.json');
const modelManifest = readJson<{ num_classes: number; weights: string }>('assets/model/model-manifest.json');

describe('knowledge base and labels', () => {
  it('bundled copies match the repo sources (run npm run sync if this fails)', () => {
    expect(labels).toEqual(rootLabels);
    expect(kb).toEqual(rootKb);
  });

  it('has exactly one complete entry per model label', () => {
    const report = validateCoverage(kb, labels);
    expect(report).toEqual({ ok: true, missingInKnowledgeBase: [], extraInKnowledgeBase: [], incompleteEntries: [] });
  });

  it('the bundled model was built for this label count, with float16 weights', () => {
    expect(modelManifest.num_classes).toBe(labels.length);
    expect(modelManifest.weights).toBe('float16');
  });

  it('reports gaps in both directions', () => {
    const partial = { ...kb };
    delete partial[labels[0]];
    partial['rice___blast'] = kb[labels[1]];
    const r = validateCoverage(partial, labels);
    expect(r.ok).toBe(false);
    expect(r.missingInKnowledgeBase).toEqual([labels[0]]);
    expect(r.extraInKnowledgeBase).toEqual(['rice___blast']);
  });

  it('splits labels like Python', () => {
    expect(splitLabel('corn___northern_leaf_blight')).toEqual(['Corn', 'Northern Leaf Blight']);
    expect(splitLabel('odd')).toEqual(['Odd', 'Unknown']);
  });

  it('falls back for unknown labels', () => {
    const e = getEntry(kb, 'potato___early_blight');
    expect(e.plant).toBe('Potato');
    expect(e.summary).toBe(FALLBACK_ENTRY.summary);
  });
});
