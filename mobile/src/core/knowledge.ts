// Port of app/knowledge_base.py: entries keyed by model label, coverage check, fallback.

export type Severity = 'none' | 'low' | 'moderate' | 'high';

export interface KnowledgeEntry {
  plant: string;
  condition: string;
  summary: string;
  common_signs: string[];
  recommended_actions: string[];
  photo_advice: string[];
  disclaimer: string;
  severity?: Severity;
  is_healthy?: boolean;
}

export type KnowledgeBase = Record<string, KnowledgeEntry>;

const REQUIRED: (keyof KnowledgeEntry)[] = [
  'plant',
  'condition',
  'summary',
  'common_signs',
  'recommended_actions',
  'photo_advice',
  'disclaimer',
];

export interface CoverageReport {
  ok: boolean;
  missingInKnowledgeBase: string[];
  extraInKnowledgeBase: string[];
  incompleteEntries: string[];
}

/** Fails when the knowledge base and the model labels differ in either direction. */
export function validateCoverage(kb: KnowledgeBase, classes: readonly string[]): CoverageReport {
  const labels = new Set(classes);
  const keys = new Set(Object.keys(kb));
  const missingInKnowledgeBase = classes.filter((c) => !keys.has(c));
  const extraInKnowledgeBase = [...keys].filter((k) => !labels.has(k));
  const incompleteEntries = [...keys].filter((k) =>
    REQUIRED.some((field) => {
      const v = kb[k][field];
      return v === undefined || v === null || (typeof v === 'string' && !v.trim()) || (Array.isArray(v) && !v.length);
    }),
  );
  return {
    ok: !missingInKnowledgeBase.length && !extraInKnowledgeBase.length && !incompleteEntries.length,
    missingInKnowledgeBase,
    extraInKnowledgeBase,
    incompleteEntries,
  };
}

/** plant___condition -> ["Plant", "Condition"], same as split_label in Python. */
export function splitLabel(label: string): [string, string] {
  const i = label.indexOf('___');
  const raw = i >= 0 ? [label.slice(0, i), label.slice(i + 3)] : [label, 'unknown'];
  const title = (s: string) =>
    s
      .replace(/_/g, ' ')
      .trim()
      .split(/\s+/)
      .map((w) => (w ? w[0].toUpperCase() + w.slice(1).toLowerCase() : w))
      .join(' ');
  return [title(raw[0]), title(raw[1])];
}

export const FALLBACK_ENTRY: Omit<KnowledgeEntry, 'plant' | 'condition'> = {
  summary: 'No guidance is available for this result.',
  common_signs: [],
  recommended_actions: ['Ask an extension officer to look at the plant.'],
  photo_advice: ['Photograph one leaf in daylight, filling the frame.'],
  disclaimer: 'Guidance, not a diagnosis.',
  severity: undefined,
  is_healthy: false,
};

export function getEntry(kb: KnowledgeBase, label: string): KnowledgeEntry {
  const hit = kb[label];
  if (hit) return hit;
  const [plant, condition] = splitLabel(label);
  return { plant, condition, ...FALLBACK_ENTRY };
}
