import type { CheckState } from '@/state/check';

export type DemoKind = 'clear' | 'close' | 'unsure' | 'refused';

/** Preview fixtures exist only in the web build; the phone apps ignore ?demo=. */
export function demoState(_kind: string | undefined): CheckState | null {
  return null;
}
