import { useLocalSearchParams } from 'expo-router';
import { View } from 'react-native';

import { Bullets } from '@/components/bullets';
import { SafetyNote } from '@/components/safety-note';
import { Screen } from '@/components/screen';
import { Section } from '@/components/section';
import { Text } from '@/components/ui/text';
import { knowledge } from '@/data';
import { t, type StringKey } from '@/i18n';

export default function Condition() {
  const { label } = useLocalSearchParams<{ label: string }>();
  const e = label ? knowledge[label] : undefined;
  if (!e) {
    return (
      <Screen back>
        <Text variant="lead">{t('condition.notFound')}</Text>
      </Screen>
    );
  }
  return (
    <Screen back>
      <View className="gap-8">
        <View className="gap-2">
          <Text variant="caption">{e.plant}</Text>
          <Text variant="display">{e.is_healthy ? t('guide.healthy') : e.condition}</Text>
          {e.severity ? <Text className="font-sans-medium">{t(`severity.${e.severity}` as StringKey)}</Text> : null}
        </View>
        <Text variant="lead" className="text-foreground">
          {e.summary}
        </Text>
        <SafetyNote />
        <Section title={t('result.signs')}>
          <Bullets items={e.common_signs} />
        </Section>
        <Section title={t('result.actions')}>
          <Bullets items={e.recommended_actions} />
        </Section>
        <Section title={t('result.photoAdvice')}>
          <Bullets items={e.photo_advice} />
        </Section>
        <Text variant="caption">{e.disclaimer}</Text>
      </View>
    </Screen>
  );
}
