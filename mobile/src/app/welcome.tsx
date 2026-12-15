import { CloudCrossIcon } from '@solar-icons/react-native/linear/cloud-cross';
import { ShieldWarningIcon } from '@solar-icons/react-native/linear/shield-warning';
import { SunIcon } from '@solar-icons/react-native/linear/sun';
import { router, useLocalSearchParams } from 'expo-router';
import * as React from 'react';
import { View } from 'react-native';

import { LogoMark } from '@/components/logo';
import { Screen } from '@/components/screen';
import { Button } from '@/components/ui/button';
import { Icon } from '@/components/ui/icon';
import { Text } from '@/components/ui/text';
import { classes, crops } from '@/data';
import { t } from '@/i18n';
import { writePrefs } from '@/lib/prefs';

export default function Welcome() {
  const params = useLocalSearchParams<{ step?: string }>();
  const [step, setStep] = React.useState(params.step === '2' ? 2 : 1);

  const finish = async () => {
    await writePrefs({ welcomeDone: true });
    router.replace('/');
  };

  if (step === 1) {
    return (
      <Screen center footer={<Button onPress={() => setStep(2)}><Text>{t('welcome.next')}</Text></Button>}>
        <View className="gap-10 pb-12">
          <View className="flex-row items-center gap-3">
            <LogoMark size={40} />
            <Text className="font-sans-semibold text-title text-primary">{t('app.name')}</Text>
          </View>
          <View className="gap-4">
            <Text variant="caption">{t('welcome.step', { current: 1, total: 2 })}</Text>
            <Text variant="display">{t('welcome.1.title')}</Text>
            <Text variant="lead">{t('welcome.1.body', { count: classes.length })}</Text>
          </View>
          <View className="flex-row flex-wrap gap-x-6 gap-y-2">
            {crops.map((c) => (
              <Text key={c} className="font-sans-medium text-title text-primary">
                {c}
              </Text>
            ))}
          </View>
        </View>
      </Screen>
    );
  }

  const facts = [
    { icon: CloudCrossIcon, title: t('welcome.2.offline.title'), body: t('welcome.2.offline.body') },
    { icon: ShieldWarningIcon, title: t('welcome.2.guidance.title'), body: t('welcome.2.guidance.body') },
    { icon: SunIcon, title: t('welcome.2.photo.title'), body: t('welcome.2.photo.body') },
  ];
  return (
    <Screen back={() => setStep(1)} footer={<Button onPress={finish}><Text>{t('welcome.start')}</Text></Button>}>
      <View className="gap-8">
        <View className="gap-4">
          <Text variant="caption">{t('welcome.step', { current: 2, total: 2 })}</Text>
          <Text variant="display">{t('welcome.2.title')}</Text>
        </View>
        <View className="gap-6">
          {facts.map((f) => (
            <View key={f.title} className="flex-row gap-4">
              <View className="h-12 w-12 items-center justify-center rounded-lg bg-secondary">
                <Icon as={f.icon} />
              </View>
              <View className="flex-1 gap-1">
                <Text variant="heading">{f.title}</Text>
                <Text className="text-muted-foreground">{f.body}</Text>
              </View>
            </View>
          ))}
        </View>
      </View>
    </Screen>
  );
}
