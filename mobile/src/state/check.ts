import { useSyncExternalStore } from 'react';

import type { CheckResult } from '@/core/analyze';
import type { Pixels } from '@/core/quality';

export interface Photo {
  uri: string;
  width: number;
  height: number;
  source: 'camera' | 'gallery';
}

export interface CheckState {
  photo?: Photo;
  pixels?: Pixels;
  result?: CheckResult;
}

let state: CheckState = {};
const listeners = new Set<() => void>();

export function setCheck(next: CheckState) {
  state = next;
  listeners.forEach((l) => l());
}

export function updateCheck(patch: Partial<CheckState>) {
  setCheck({ ...state, ...patch });
}

export function getCheck() {
  return state;
}

export function useCheck(): CheckState {
  return useSyncExternalStore(
    (l) => {
      listeners.add(l);
      return () => listeners.delete(l);
    },
    () => state,
    () => state,
  );
}
