import { router, useLocalSearchParams } from 'expo-router';
import * as React from 'react';
import { View } from 'react-native';

import { PhotoFrame, usePhotoHeight } from '@/components/photo-frame';
import { Screen } from '@/components/screen';
import { Button } from '@/components/ui/button';
import { Text } from '@/components/ui/text';
import { demoState } from '@/engine/demo';
import { pickPhoto } from '@/engine/photo';
import { t } from '@/i18n';
import { setCheck, useCheck } from '@/state/check';

export default function Preview() {
  const { demo } = useLocalSearchParams<{ demo?: string }>();
  React.useEffect(() => {
    const d = demoState(demo);
    if (d) setCheck({ photo: d.photo });
  }, [demo]);

  const { photo } = useCheck();
  const height = usePhotoHeight(photo, 360);
  if (!photo) return null;

  const again = async () => {
    const out = await pickPhoto(photo.source).catch(() => null);
    if (out?.kind === 'photo') setCheck({ photo: out.photo });
  };

  return (
    <Screen
      back
      footer={
        <>
          <Button onPress={() => router.replace(demo ? `/check/checking?demo=${demo}` : '/check/checking')}>
            <Text>{t('preview.check')}</Text>
          </Button>
          <Button variant="outline" onPress={again}>
            <Text>{t(photo.source === 'camera' ? 'preview.retake' : 'preview.another')}</Text>
          </Button>
        </>
      }
    >
      <View className="gap-6">
        <View className="gap-2">
          <Text variant="title">{t('preview.title')}</Text>
          <Text variant="lead">{t('preview.body')}</Text>
        </View>
        <PhotoFrame photo={photo} height={height} />
      </View>
    </Screen>
  );
}
