import { AltArrowRightIcon } from '@solar-icons/react-native/linear/alt-arrow-right';
import { router } from 'expo-router';
import { Pressable, View } from 'react-native';

import { Screen } from '@/components/screen';
import { Icon } from '@/components/ui/icon';
import { Text } from '@/components/ui/text';
import { classes, cropGroups, entryFor } from '@/data';
import { t, type StringKey } from '@/i18n';

const SEVERITY_DOT: Record<string, string> = {
  none: 'bg-primary',
  low: 'bg-muted-foreground',
  moderate: 'bg-caution',
  high: 'bg-destructive',
};

export default function Guide() {
  return (
    <Screen inTabs>
      <View className="gap-8">
        <View className="gap-2">
          <Text variant="display">{t('guide.title')}</Text>
          <Text variant="lead">{t('guide.body', { count: classes.length })}</Text>
        </View>
        {cropGroups().map((g) => (
          <View key={g.crop} className="gap-2">
            <Text variant="title" className="text-primary">
              {g.crop}
            </Text>
            <View className="border-t border-border">
              {g.labels.map((label) => {
                const e = entryFor(label);
                const sev = e.severity ?? 'low';
                return (
                  <Pressable
                    key={label}
                    onPress={() => router.push({ pathname: '/condition/[label]', params: { label } })}
                    className="min-h-16 flex-row items-center gap-3 border-b border-border py-3 active:bg-secondary"
                    accessibilityRole="button"
                  >
                    <View className="flex-1 gap-0.5">
                      <Text className="font-sans-medium">{e.is_healthy ? t('guide.healthy') : e.condition}</Text>
                      <View className="flex-row items-center gap-2">
                        <View className={`h-2.5 w-2.5 rounded-sm ${SEVERITY_DOT[sev]}`} />
                        <Text variant="caption">{t(`severity.${sev}` as StringKey)}</Text>
                      </View>
                    </View>
                    <Icon as={AltArrowRightIcon} className="text-muted-foreground" />
                  </Pressable>
                );
              })}
            </View>
          </View>
        ))}
      </View>
    </Screen>
  );
}
