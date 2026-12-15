import { Image } from 'expo-image';
import { View } from 'react-native';

import { Viewfinder } from '@/components/viewfinder';
import { cn } from '@/lib/utils';
import type { Photo } from '@/state/check';

/** The user's leaf photo, framed by the viewfinder marks. */
export function PhotoFrame({ photo, height, dim = false }: { photo: Photo; height: number; dim?: boolean }) {
  return (
    <Viewfinder className="p-2">
      <View className="overflow-hidden rounded-md bg-secondary" style={{ height }}>
        <Image
          source={{ uri: photo.uri }}
          style={{ width: '100%', height: '100%', opacity: dim ? 0.55 : 1 }}
          contentFit="cover"
          accessibilityIgnoresInvertColors
        />
      </View>
    </Viewfinder>
  );
}

export function usePhotoHeight(photo: Photo | undefined, max: number) {
  if (!photo) return max;
  // Portrait photos stay tall but capped; landscape ones keep their shape
  return Math.min(max, Math.round((312 * photo.height) / Math.max(1, photo.width)));
}

export const photoClass = cn('w-full');
