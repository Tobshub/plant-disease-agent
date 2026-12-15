import { decide } from '@/core/decide';
import type { QualityReason, QualityResult } from '@/core/quality';
import { classes } from '@/data';
import type { CheckState } from '@/state/check';

import fixtures from './demo-fixtures.web.json';

// Web preview only: real Python-checked outputs for licensed test photos
// (test/fixtures/golden.json), so screenshots show genuine numbers.
const IMAGES = {
  clear: require('../../assets/demo/clear.png'),
  close: require('../../assets/demo/close.png'),
  unsure: require('../../assets/demo/unsure.png'),
  refused: require('../../assets/demo/refused.png'),
};

export type DemoKind = keyof typeof IMAGES;

export function demoState(kind: string | undefined): CheckState | null {
  if (!kind || !(kind in IMAGES)) return null;
  const k = kind as DemoKind;
  const f = fixtures[k];
  const src = IMAGES[k];
  const uri = typeof src === 'string' ? src : (src?.uri ?? src?.default ?? '');
  const photo = { uri, width: f.width, height: f.height, source: 'camera' as const };
  const quality: QualityResult = {
    accepted: !f.reasons.length,
    reasons: f.reasons as QualityReason[],
    metrics: f.metrics,
  };
  if (!f.logits) return { photo, result: { kind: 'refused', quality } };
  // "Close call" cannot happen with the real thresholds (see core/decide.ts), so the
  // preview uses test thresholds (30% confidence, 25 point margin) to show that screen.
  const thresholds = k === 'close' ? { minimumConfidence: 0.3, minimumMargin: 0.25 } : undefined;
  return { photo, result: { kind: 'decided', quality, decision: decide(f.logits, classes, 3, thresholds) } };
}
