import { unzlibSync } from 'fflate';

import type { Pixels } from './quality';

// Minimal PNG decoder for the analysis image. We decode PNG ourselves instead of
// using fast-png because fast-png creates a TextDecoder('latin1') when it loads,
// and Expo's native TextDecoder only supports UTF-8, so it throws on device.
// Supports 8-bit, non-interlaced PNGs of every colour type, which covers what
// expo-image-manipulator writes.

const SIGNATURE = [137, 80, 78, 71, 13, 10, 26, 10];

function u32(b: Uint8Array, o: number) {
  return ((b[o] << 24) | (b[o + 1] << 16) | (b[o + 2] << 8) | b[o + 3]) >>> 0;
}

export function decodePng(bytes: Uint8Array): Pixels {
  for (let i = 0; i < 8; i++) if (bytes[i] !== SIGNATURE[i]) throw new Error('Not a PNG file');
  let width = 0;
  let height = 0;
  let depth = 0;
  let colorType = 0;
  let interlace = 0;
  let palette: Uint8Array | null = null;
  const idat: Uint8Array[] = [];
  let off = 8;
  while (off + 8 <= bytes.length) {
    const len = u32(bytes, off);
    const type = String.fromCharCode(bytes[off + 4], bytes[off + 5], bytes[off + 6], bytes[off + 7]);
    const data = bytes.subarray(off + 8, off + 8 + len);
    if (type === 'IHDR') {
      width = u32(data, 0);
      height = u32(data, 4);
      depth = data[8];
      colorType = data[9];
      interlace = data[12];
    } else if (type === 'PLTE') {
      palette = data;
    } else if (type === 'IDAT') {
      idat.push(data);
    } else if (type === 'IEND') {
      break;
    }
    off += 12 + len;
  }
  if (!width || !height) throw new Error('PNG has no header');
  if (depth !== 8) throw new Error(`Unsupported PNG bit depth ${depth}`);
  if (interlace !== 0) throw new Error('Interlaced PNG is not supported');
  const channelsIn = { 0: 1, 2: 3, 3: 1, 4: 2, 6: 4 }[colorType as 0 | 2 | 3 | 4 | 6];
  if (!channelsIn) throw new Error(`Unsupported PNG colour type ${colorType}`);

  let total = 0;
  for (const c of idat) total += c.length;
  const joined = new Uint8Array(total);
  let p = 0;
  for (const c of idat) {
    joined.set(c, p);
    p += c.length;
  }
  const raw = unzlibSync(joined);

  const bpp = channelsIn;
  const stride = width * bpp;
  const img = new Uint8Array(height * stride);
  let src = 0;
  for (let y = 0; y < height; y++) {
    const filter = raw[src++];
    const row = y * stride;
    const prev = row - stride;
    for (let x = 0; x < stride; x++) {
      const v = raw[src++];
      const a = x >= bpp ? img[row + x - bpp] : 0;
      const b = y > 0 ? img[prev + x] : 0;
      const c = x >= bpp && y > 0 ? img[prev + x - bpp] : 0;
      let out: number;
      switch (filter) {
        case 0:
          out = v;
          break;
        case 1:
          out = v + a;
          break;
        case 2:
          out = v + b;
          break;
        case 3:
          out = v + ((a + b) >> 1);
          break;
        case 4: {
          const pa = Math.abs(b - c);
          const pb = Math.abs(a - c);
          const pc = Math.abs(a + b - 2 * c);
          out = v + (pa <= pb && pa <= pc ? a : pb <= pc ? b : c);
          break;
        }
        default:
          throw new Error(`Bad PNG filter ${filter}`);
      }
      img[row + x] = out & 255;
    }
  }

  if (colorType === 2 || colorType === 6) {
    return { width, height, channels: colorType === 2 ? 3 : 4, data: img };
  }
  // Grey, grey + alpha, or palette: expand to RGB
  const n = width * height;
  const rgb = new Uint8Array(n * 3);
  for (let i = 0; i < n; i++) {
    if (colorType === 3) {
      if (!palette) throw new Error('PNG palette missing');
      const k = img[i] * 3;
      rgb[i * 3] = palette[k];
      rgb[i * 3 + 1] = palette[k + 1];
      rgb[i * 3 + 2] = palette[k + 2];
    } else {
      const v = img[i * bpp];
      rgb[i * 3] = v;
      rgb[i * 3 + 1] = v;
      rgb[i * 3 + 2] = v;
    }
  }
  return { width, height, channels: 3, data: rgb };
}

/** RGB(A) uint8 pixels -> float32 NHWC tensor data (values 0-255) for the model. */
export function toModelInput(px: Pixels): Float32Array {
  const n = px.width * px.height;
  const out = new Float32Array(n * 3);
  for (let i = 0, a = 0, b = 0; i < n; i++, a += px.channels, b += 3) {
    out[b] = px.data[a];
    out[b + 1] = px.data[a + 1];
    out[b + 2] = px.data[a + 2];
  }
  return out;
}
