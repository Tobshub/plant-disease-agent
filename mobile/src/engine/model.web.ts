import type { Pixels } from '@/core/quality';

// The web build exists only to preview the interface. The model runs on
// Android and iOS through onnxruntime-react-native; see src/engine/model.ts.
export function warmUp() {
  return Promise.resolve(null);
}

export async function runModel(_px: Pixels): Promise<Float32Array> {
  throw new Error('The leaf check runs only in the Android and iOS apps.');
}
