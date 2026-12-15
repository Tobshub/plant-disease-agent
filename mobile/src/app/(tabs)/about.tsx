import Constants from 'expo-constants';
import { View } from 'react-native';

import { Bullets } from '@/components/bullets';
import { LogoMark } from '@/components/logo';
import { Screen } from '@/components/screen';
import { Section } from '@/components/section';
import { Text } from '@/components/ui/text';
import { DEFAULT_THRESHOLDS } from '@/core/decide';
import { assetManifest, classes } from '@/data';
import { t } from '@/i18n';
import { percent } from '@/components/score-rail';

export default function About() {
  const version = Constants.expoConfig?.version ?? '1.0.0';
  const modelId = assetManifest.model.sha256.slice(0, 8);
  return (
    <Screen inTabs>
      <View className="gap-10">
        <View className="flex-row items-center gap-3">
          <LogoMark size={40} />
          <Text variant="display">{t('about.title')}</Text>
        </View>
        <Section title={t('about.what.title')}>
          <Text>{t('about.what.body', { count: classes.length })}</Text>
        </Section>
        <Section title={t('about.how.title')}>
          <Bullets
            items={[
              t('about.how.quality'),
              t('about.how.clear', { percent: percent(DEFAULT_THRESHOLDS.minimumConfidence) }),
              t('about.how.unsure'),
            ]}
          />
          <Text className="text-muted-foreground">{t('about.how.accuracy')}</Text>
        </Section>
        <Section title={t('about.privacy.title')}>
          <Text>{t('about.privacy.body')}</Text>
        </Section>
        <Section title={t('about.help.title')}>
          <Text>{t('about.help.body')}</Text>
        </Section>
        <Section title={t('about.version.title')}>
          <Text>{t('about.version.app', { version })}</Text>
          <Text>{t('about.version.model', { id: modelId, count: assetManifest.numClasses })}</Text>
        </Section>
        <Section title={t('about.credits.title')}>
          <View className="gap-2">
            <Text variant="caption">{t('about.credits.icons')}</Text>
            <Text variant="caption">{t('about.credits.font')}</Text>
            <Text variant="caption">{t('about.credits.runtime')}</Text>
            <Text variant="caption">{t('about.credits.design')}</Text>
          </View>
        </Section>
      </View>
    </Screen>
  );
}
