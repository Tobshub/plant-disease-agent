import { CheckCircleIcon } from '@solar-icons/react-native/linear/check-circle';
import { router, useLocalSearchParams } from 'expo-router';
import * as React from 'react';
import { ActivityIndicator, View } from 'react-native';

import { PhotoFrame } from '@/components/photo-frame';
import { Screen } from '@/components/screen';
import { Button } from '@/components/ui/button';
import { Icon } from '@/components/ui/icon';
import { Text } from '@/components/ui/text';
import { classes } from '@/data';
import { runCheck } from '@/engine/check';
import { demoState } from '@/engine/demo';
import { loadAnalysisPixels } from '@/engine/photo';
import { t } from '@/i18n';
import { COLORS } from '@/lib/theme';
import { getCheck, setCheck, updateCheck, useCheck } from '@/state/check';

type Stage = 'quality' | 'match' | 'failed';

const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

export default function Checking() {
  const { demo } = useLocalSearchParams<{ demo?: string }>();
  const { photo } = useCheck();
  // Web preview (?demo=) holds on the "comparing" step so it can be captured
  const [stage, setStage] = React.useState<Stage>(() => (demoState(demo) ? 'match' : 'quality'));
  const [attempt, setAttempt] = React.useState(0);

  React.useEffect(() => {
    let alive = true;
    const d = demoState(demo);
    if (d) {
      setCheck({ photo: d.photo });
      return;
    }
    const current = getCheck().photo;
    if (!current) {
      router.replace('/');
      return;
    }
    (async () => {
      try {
        const started = Date.now();
        const pixels = await loadAnalysisPixels(current);
        if (!alive) return;
        setStage('match');
        const result = await runCheck(pixels);
        // Keep each step on screen long enough to read
        await wait(Math.max(0, 700 - (Date.now() - started)));
        if (!alive) return;
        updateCheck({ pixels, result });
        router.replace('/check/result');
      } catch {
        if (alive) setStage('failed');
      }
    })();
    return () => {
      alive = false;
    };
  }, [demo, attempt]);

  if (!photo) return null;

  if (stage === 'failed') {
    return (
      <Screen
        back={() => router.replace('/')}
        footer={
          <Button onPress={() => { setStage('quality'); setAttempt((a) => a + 1); }}>
            <Text>{t('checking.tryAgain')}</Text>
          </Button>
        }
      >
        <View className="gap-3">
          <Text variant="title">{t('checking.failed')}</Text>
          <Text variant="lead">{t('checking.failedBody')}</Text>
        </View>
      </Screen>
    );
  }

  const steps: { key: Stage; label: string }[] = [
    { key: 'quality', label: t('checking.quality') },
    { key: 'match', label: t('checking.match', { count: classes.length }) },
  ];
  const activeIndex = steps.findIndex((s) => s.key === stage);

  return (
    <Screen center>
      <View className="gap-8 pb-12">
        <PhotoFrame photo={photo} height={240} />
        <View className="gap-6" accessibilityLiveRegion="polite">
          <Text variant="title">{t('checking.title')}</Text>
          {steps.map((s, i) => (
            <View key={s.key} className="h-8 flex-row items-center gap-3">
              <View className="w-7 items-center">
                {i < activeIndex ? (
                  <Icon as={CheckCircleIcon} className="text-primary" />
                ) : i === activeIndex ? (
                  <ActivityIndicator color={COLORS.primary} />
                ) : (
                  <View className="h-3 w-3 rounded-sm bg-border" />
                )}
              </View>
              <Text className={i > activeIndex ? 'text-muted-foreground' : 'font-sans-medium'}>{s.label}</Text>
            </View>
          ))}
        </View>
      </View>
    </Screen>
  );
}
