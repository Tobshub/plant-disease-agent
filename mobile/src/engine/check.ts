import { analyze, type CheckResult } from '@/core/analyze';
import { classes } from '@/data';
import type { Pixels } from '@/core/quality';

import { runModel } from './model';

export function runCheck(px: Pixels): Promise<CheckResult> {
  return analyze(px, classes, runModel);
}
