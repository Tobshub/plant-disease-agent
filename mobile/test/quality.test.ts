import { assessImageQuality } from '../src/core/quality';
import { golden, loadFixture } from './helpers';

describe('quality checks match the Python app on PNG fixtures', () => {
  it('has fixtures for every rejection reason and for accepted photos', () => {
    const seen = new Set(golden.images.flatMap((g) => g.reasons));
    for (const r of ['too_small', 'too_dark', 'too_bright', 'low_contrast', 'too_blurry', 'not_a_leaf']) {
      expect(seen).toContain(r);
    }
    expect(golden.images.some((g) => g.accepted)).toBe(true);
  });

  it.each(golden.images.map((g) => [g.file, g] as const))('%s', (_file, g) => {
    const q = assessImageQuality(loadFixture(g.file));
    expect(q.accepted).toBe(g.accepted);
    expect(q.reasons).toEqual(g.reasons);
    for (const [k, v] of Object.entries(g.metrics)) {
      const got = (q.metrics as unknown as Record<string, number>)[k];
      const rel = Math.abs(got - v) / Math.max(1e-6, Math.abs(v));
      expect({ metric: k, rel: rel < 1e-4 }).toEqual({ metric: k, rel: true });
    }
  });
});
