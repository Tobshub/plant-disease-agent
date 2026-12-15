import { analyze } from '../src/core/analyze';
import { golden, loadFixture } from './helpers';

describe('analyze runs the model only on photos that pass the quality gate', () => {
  it('refuses a blurry photo without calling the model', async () => {
    const g = golden.images.find((x) => !x.accepted && x.reasons.includes('too_blurry'))!;
    const run = jest.fn();
    const res = await analyze(loadFixture(g.file), golden.classes, run);
    expect(res.kind).toBe('refused');
    expect(run).not.toHaveBeenCalled();
  });

  it('decides an accepted photo from the model output', async () => {
    const g = golden.images.find((x) => x.accepted && x.status === 'accepted')!;
    const res = await analyze(loadFixture(g.file), golden.classes, async () => g.logits!);
    expect(res.kind).toBe('decided');
    if (res.kind === 'decided') expect(res.decision.predictions[0].label).toBe(g.predictions![0].label);
  });
});
