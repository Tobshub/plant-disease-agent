// Port of app/image_quality.py (assess_image_quality). Constants copied from the Python app.
// Input is the analysis image: RGB(A) pixels with the long edge at most 512 px.
// Verified against Python on the PNG fixtures in test/fixtures (see test/quality.test.ts).

export const QUALITY_LIMITS = {
  minWidth: 64,
  minHeight: 64,
  blurVarianceMin: 40,
  darkMeanMax: 25,
  darkPixelRatioMax: 0.85,
  brightMeanMin: 215,
  brightPixelRatioMax: 0.85,
  contrastStdMin: 12,
  greenLeafFractionMin: 0.05,
} as const;

export type QualityReason =
  | 'too_small'
  | 'too_dark'
  | 'too_bright'
  | 'low_contrast'
  | 'too_blurry'
  | 'not_a_leaf';

export interface Pixels {
  width: number;
  height: number;
  channels: 3 | 4;
  data: Uint8Array | Uint8ClampedArray;
}

export interface QualityMetrics {
  width: number;
  height: number;
  mean_brightness: number;
  std_brightness: number;
  dark_pixel_ratio: number;
  bright_pixel_ratio: number;
  blur_variance: number;
  green_leaf_fraction: number;
}

export interface QualityResult {
  accepted: boolean;
  /** Every failing check, in the same order as the Python app. */
  reasons: QualityReason[];
  metrics: QualityMetrics;
}

const f = Math.fround;

export function assessImageQuality(img: Pixels): QualityResult {
  const { width, height, channels, data } = img;
  const n = width * height;
  const gray = new Float32Array(n);
  let greenCount = 0;
  const g004 = f(0.04);
  const g002 = f(0.02);
  const g012 = f(0.12);
  for (let i = 0, p = 0; i < n; i++, p += channels) {
    const r = data[p];
    const g = data[p + 1];
    const b = data[p + 2];
    // PIL convert("L"): ITU-R 601 luma in fixed point
    gray[i] = (r * 19595 + g * 38470 + b * 7471 + 0x8000) >> 16;
    // green_leaf_fraction uses float32 maths in numpy
    const rf = f(r / 255);
    const gf = f(g / 255);
    const bf = f(b / 255);
    if (gf > f(rf + g004) && gf > f(bf + g002) && gf > g012) greenCount++;
  }

  let sum = 0;
  let dark = 0;
  let bright = 0;
  for (let i = 0; i < n; i++) {
    const v = gray[i];
    sum += v;
    if (v < 40) dark++;
    if (v > 215) bright++;
  }
  const mean = n ? sum / n : 0;
  let sq = 0;
  for (let i = 0; i < n; i++) {
    const d = gray[i] - mean;
    sq += d * d;
  }
  const std = n ? Math.sqrt(sq / n) : 0;

  // Variance of the 4-neighbour Laplacian with edge padding
  const at = (y: number, x: number) =>
    gray[Math.min(height - 1, Math.max(0, y)) * width + Math.min(width - 1, Math.max(0, x))];
  let ls = 0;
  let lss = 0;
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const v = at(y - 1, x) + at(y + 1, x) + at(y, x - 1) + at(y, x + 1) - 4 * gray[y * width + x];
      ls += v;
      lss += v * v;
    }
  }
  const lmean = n ? ls / n : 0;
  const blur = n ? lss / n - lmean * lmean : 0;

  const metrics: QualityMetrics = {
    width,
    height,
    mean_brightness: mean,
    std_brightness: std,
    dark_pixel_ratio: n ? dark / n : 1,
    bright_pixel_ratio: n ? bright / n : 0,
    blur_variance: blur,
    green_leaf_fraction: n ? greenCount / n : 0,
  };

  const L = QUALITY_LIMITS;
  const reasons: QualityReason[] = [];
  if (width < L.minWidth || height < L.minHeight) reasons.push('too_small');
  if (mean <= L.darkMeanMax || metrics.dark_pixel_ratio >= L.darkPixelRatioMax) reasons.push('too_dark');
  if (mean >= L.brightMeanMin || metrics.bright_pixel_ratio >= L.brightPixelRatioMax) reasons.push('too_bright');
  if (std < L.contrastStdMin) reasons.push('low_contrast');
  if (blur < L.blurVarianceMin) reasons.push('too_blurry');
  if (metrics.green_leaf_fraction < L.greenLeafFractionMin) reasons.push('not_a_leaf');
  return { accepted: reasons.length === 0, reasons, metrics };
}
