import { ImageManipulator, SaveFormat } from 'expo-image-manipulator';
import * as ImagePicker from 'expo-image-picker';

import { decodePng } from '@/core/png';
import type { Pixels } from '@/core/quality';
import { base64ToBytes } from '@/lib/base64';
import type { Photo } from '@/state/check';

/** The quality checks and the model both look at this size (long edge, px). */
export const ANALYSIS_LONG_EDGE = 512;

export type PickOutcome =
  | { kind: 'photo'; photo: Photo }
  | { kind: 'cancelled' }
  | { kind: 'denied'; source: Photo['source'] };

export async function pickPhoto(source: Photo['source']): Promise<PickOutcome> {
  // The gallery opens the system photo picker, which needs no permission on
  // Android or iOS. Only the camera asks.
  if (source === 'camera') {
    const permission = await ImagePicker.requestCameraPermissionsAsync();
    if (!permission.granted) return { kind: 'denied', source };
  }

  const options: ImagePicker.ImagePickerOptions = {
    mediaTypes: ['images'],
    allowsEditing: false,
    quality: 1,
    exif: false,
  };
  const res =
    source === 'camera' ? await ImagePicker.launchCameraAsync(options) : await ImagePicker.launchImageLibraryAsync(options);
  if (res.canceled || !res.assets?.length) return { kind: 'cancelled' };
  const a = res.assets[0];
  return { kind: 'photo', photo: { uri: a.uri, width: a.width, height: a.height, source } };
}

/**
 * Makes the analysis image: orientation baked in, long edge at most 512 px
 * (never upscaled), exported as PNG so the pixels are exact, then decoded in JS.
 */
export async function loadAnalysisPixels(photo: Photo): Promise<Pixels> {
  const ctx = ImageManipulator.manipulate(photo.uri);
  const long = Math.max(photo.width, photo.height);
  if (long > ANALYSIS_LONG_EDGE) {
    ctx.resize(photo.width >= photo.height ? { width: ANALYSIS_LONG_EDGE } : { height: ANALYSIS_LONG_EDGE });
  }
  const ref = await ctx.renderAsync();
  const saved = await ref.saveAsync({ format: SaveFormat.PNG, base64: true });
  if (!saved.base64) throw new Error('The image could not be read');
  return decodePng(base64ToBytes(saved.base64));
}
