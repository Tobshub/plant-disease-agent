import { decide, DEFAULT_THRESHOLDS, softmax } from '../src/core/decide';
import { golden } from './helpers';

const close = (a: number, b: number) => Math.abs(a - b) < 1e-5;

describe('decision logic matches the Python app', () => {
  const withLogits = golden.images.filter((g) => g.logits);

  it('uses the same thresholds as Python', () => {
    expect(DEFAULT_THRESHOLDS).toEqual({ minimumConfidence: 0.65, minimumMargin: 0.15 });
  });

  it.each(withLogits.map((g) => [g.file, g] as const))('photo %s', (_f, g) => {
    const d = decide(g.logits!, golden.classes);
    expect(d.status).toBe(g.status);
    expect(d.predictions.map((p) => p.label)).toEqual(g.predictions!.map((p) => p.label));
    d.predictions.forEach((p, i) => expect(close(p.confidence, g.predictions![i].confidence)).toBe(true));
  });

  it.each(golden.logit_cases.map((c) => [c.name, c] as const))('logits %s', (_n, c) => {
    const d = decide(c.logits, golden.classes, 3, {
      minimumConfidence: c.thresholds.minimum_confidence,
      minimumMargin: c.thresholds.minimum_margin,
    });
    expect(d.status).toBe(c.status);
    d.predictions.forEach((p, i) => {
      expect(close(p.confidence, c.predictions[i].confidence)).toBe(true);
      // Exact ties (e.g. all-zero logits) may be listed in any order, as in numpy
      const tied = Array.from(softmax(c.logits)).filter((q) => close(q, p.confidence)).length > 1;
      if (!tied) expect(p.label).toBe(c.predictions[i].label);
    });
    expect(close(d.topTwoMargin, c.margin)).toBe(true);
  });

  it('covers all three statuses', () => {
    const statuses = new Set(golden.logit_cases.map((c) => c.status));
    expect([...statuses].sort()).toEqual(['accepted', 'ambiguous', 'uncertain']);
  });

  it('rejects a model whose output size does not match the labels', () => {
    expect(() => decide([1, 2, 3], golden.classes)).toThrow();
  });
});
