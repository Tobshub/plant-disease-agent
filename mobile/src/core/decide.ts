// Port of PlantDiseaseClassifier.predict post-processing (app/inference.py).

export interface Thresholds {
  minimumConfidence: number;
  minimumMargin: number;
}

export const DEFAULT_THRESHOLDS: Thresholds = { minimumConfidence: 0.65, minimumMargin: 0.15 };

/**
 * accepted  -> "Clear result"
 * ambiguous -> "Close call" (unreachable with the default thresholds: top-1 >= 0.65 leaves a margin >= 0.30)
 * uncertain -> "Not sure"
 */
export type DecisionStatus = 'accepted' | 'ambiguous' | 'uncertain';

export interface Prediction {
  classId: number;
  label: string;
  confidence: number;
}

export interface Decision {
  status: DecisionStatus;
  predictions: Prediction[];
  topTwoMargin: number;
}

export function softmax(logits: ArrayLike<number>): Float64Array {
  let max = -Infinity;
  for (let i = 0; i < logits.length; i++) max = Math.max(max, logits[i]);
  const e = new Float64Array(logits.length);
  let s = 0;
  for (let i = 0; i < logits.length; i++) {
    e[i] = Math.exp(logits[i] - max);
    s += e[i];
  }
  for (let i = 0; i < e.length; i++) e[i] /= s;
  return e;
}

export function decide(
  logits: ArrayLike<number>,
  classes: readonly string[],
  topK = 3,
  t: Thresholds = DEFAULT_THRESHOLDS,
): Decision {
  if (logits.length !== classes.length) {
    throw new Error(`Model returned ${logits.length} scores for ${classes.length} labels`);
  }
  const p = softmax(logits);
  const ranked = Array.from(p, (confidence, classId) => ({ classId, label: classes[classId], confidence }))
    // Highest first. Exact ties keep label order (numpy's order for ties is unspecified).
    .sort((a, b) => b.confidence - a.confidence)
    .slice(0, Math.max(1, Math.min(topK, classes.length)));
  const topTwoMargin = ranked[0].confidence - (ranked[1]?.confidence ?? 0);
  // Order matters: confidence first, then margin (same as Python)
  const status: DecisionStatus =
    ranked[0].confidence < t.minimumConfidence
      ? 'uncertain'
      : topTwoMargin < t.minimumMargin
        ? 'ambiguous'
        : 'accepted';
  return { status, predictions: ranked, topTwoMargin };
}
