import { Asset } from 'expo-asset';
import { InferenceSession, Tensor } from 'onnxruntime-react-native';

import { toModelInput } from '@/core/png';
import type { Pixels } from '@/core/quality';

// Built by scripts/export_mobile_model.py: input "pixels" float32 [1,H,W,3] (0-255),
// resize + normalisation happen inside the graph; output "logits" [1, classes].
// eslint-disable-next-line @typescript-eslint/no-require-imports
const MODEL = require('../../assets/model/leafwise.onnx');

let session: Promise<InferenceSession> | null = null;

async function load(): Promise<InferenceSession> {
  const asset = Asset.fromModule(MODEL);
  await asset.downloadAsync();
  const uri = asset.localUri ?? asset.uri;
  return InferenceSession.create(uri.replace(/^file:\/\//, ''));
}

export function warmUp() {
  if (!session) {
    session = load();
    session.catch(() => {
      session = null;
    });
  }
  return session;
}

export async function runModel(px: Pixels): Promise<Float32Array> {
  const s = await warmUp();
  const input = new Tensor('float32', toModelInput(px), [1, px.height, px.width, 3]);
  const out = await s.run({ pixels: input });
  return out.logits.data as Float32Array;
}
