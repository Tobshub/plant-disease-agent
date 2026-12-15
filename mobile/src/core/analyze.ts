import { decide, type Decision, type Thresholds, DEFAULT_THRESHOLDS } from './decide';
import { assessImageQuality, type Pixels, type QualityResult } from './quality';

export type CheckResult =
  | { kind: 'refused'; quality: QualityResult }
  | { kind: 'decided'; quality: QualityResult; decision: Decision };

export type RunModel = (px: Pixels) => Promise<ArrayLike<number>>;

/** Same order as run_if_quality_ok in Python: quality gate first, the model only on accepted photos. */
export async function analyze(
  px: Pixels,
  classes: readonly string[],
  runModel: RunModel,
  thresholds: Thresholds = DEFAULT_THRESHOLDS,
): Promise<CheckResult> {
  const quality = assessImageQuality(px);
  if (!quality.accepted) return { kind: 'refused', quality };
  const logits = await runModel(px);
  return { kind: 'decided', quality, decision: decide(logits, classes, 3, thresholds) };
}
