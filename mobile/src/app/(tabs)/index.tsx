import { CameraIcon } from '@solar-icons/react-native/linear/camera';
import { GalleryIcon } from '@solar-icons/react-native/linear/gallery';
import { LeafIcon } from '@solar-icons/react-native/linear/leaf';
import { SmartphoneIcon } from '@solar-icons/react-native/linear/smartphone';
import { SunIcon } from '@solar-icons/react-native/linear/sun';
import * as Linking from 'expo-linking';
import { router } from 'expo-router';
import * as React from 'react';
import { View } from 'react-native';

import { LogoMark } from '@/components/logo';
import { Screen } from '@/components/screen';
import { Button } from '@/components/ui/button';
import { Icon } from '@/components/ui/icon';
import { Text } from '@/components/ui/text';
import { Viewfinder } from '@/components/viewfinder';
import { crops } from '@/data';
import { warmUp } from '@/engine/model';
import { pickPhoto } from '@/engine/photo';
import { t, type StringKey } from '@/i18n';
import { setCheck } from '@/state/check';

const TIPS: { icon: typeof SunIcon; key: StringKey }[] = [
  { icon: SunIcon, key: 'home.tip.light' },
  { icon: LeafIcon, key: 'home.tip.close' },
  { icon: SmartphoneIcon, key: 'home.tip.steady' },
];

export default function Home() {
  const [notice, setNotice] = React.useState<{ text: string; settings: boolean } | null>(null);

  React.useEffect(() => {
    // Load the model in the background so the first check is quick
    warmUp().catch(() => {});
  }, []);

  const start = async (source: 'camera' | 'gallery') => {
    setNotice(null);
    try {
      const out = await pickPhoto(source);
      if (out.kind === 'denied') {
        setNotice({ text: t(source === 'camera' ? 'home.permission.camera' : 'home.permission.photos'), settings: true });
        return;
      }
      if (out.kind === 'cancelled') return;
      setCheck({ photo: out.photo });
      router.push('/check/preview');
    } catch {
      setNotice({ text: t('home.error'), settings: false });
    }
  };

  return (
    <Screen
      inTabs
      footer={
        <>
          <Button onPress={() => start('camera')}>
            <Icon as={CameraIcon} />
            <Text>{t('home.camera')}</Text>
          </Button>
          <Button variant="outline" onPress={() => start('gallery')}>
            <Icon as={GalleryIcon} />
            <Text>{t('home.gallery')}</Text>
          </Button>
        </>
      }
    >
      <View className="gap-8">
        <View className="flex-row items-center gap-2">
          <LogoMark size={28} />
          <Text className="font-sans-semibold text-lead text-primary">{t('app.name')}</Text>
        </View>
        <View className="gap-3">
          <Text variant="display">{t('home.title')}</Text>
          <Text variant="lead">{t('home.body')}</Text>
        </View>

        <Viewfinder className="px-6 py-6">
          <Text variant="caption" className="mb-3">
            {t('home.crops')}
          </Text>
          <View className="flex-row flex-wrap gap-y-2">
            {crops.map((c) => (
              <Text key={c} className="w-1/2 font-sans-medium text-title text-primary">
                {c}
              </Text>
            ))}
          </View>
        </Viewfinder>

        <View className="gap-4">
          <Text variant="heading">{t('home.tips')}</Text>
          {TIPS.map((tip) => (
            <View key={tip.key} className="flex-row items-center gap-3">
              <Icon as={tip.icon} className="text-muted-foreground" />
              <Text className="flex-1">{t(tip.key)}</Text>
            </View>
          ))}
        </View>

        {notice ? (
          <View className="gap-3 rounded-lg bg-refused-soft p-4">
            <Text>{notice.text}</Text>
            {notice.settings ? (
              <Button variant="outline" size="sm" className="self-start" onPress={() => Linking.openSettings()}>
                <Text>{t('home.openSettings')}</Text>
              </Button>
            ) : null}
          </View>
        ) : null}
      </View>
    </Screen>
  );
}
