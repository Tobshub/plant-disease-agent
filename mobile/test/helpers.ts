import fs from 'node:fs';
import path from 'node:path';

import { decodePng } from '../src/core/png';

export const FIXTURES = path.join(__dirname, 'fixtures');

export interface GoldenImage {
  file: string;
  accepted: boolean;
  reasons: string[];
  metrics: Record<string, number>;
  logits?: number[];
  status?: string;
  predictions?: { label: string; confidence: number }[];
}

export interface GoldenCase {
  name: string;
  logits: number[];
  status: string;
  predictions: { label: string; confidence: number }[];
  margin: number;
  thresholds: { minimum_confidence: number; minimum_margin: number };
}

export const golden: { classes: string[]; images: GoldenImage[]; logit_cases: GoldenCase[] } = JSON.parse(
  fs.readFileSync(path.join(FIXTURES, 'golden.json'), 'utf8'),
);

export function loadFixture(file: string) {
  return decodePng(new Uint8Array(fs.readFileSync(path.join(FIXTURES, 'images', file))));
}

export function readJson<T>(rel: string): T {
  return JSON.parse(fs.readFileSync(path.join(__dirname, '..', rel), 'utf8')) as T;
}
