import { ShieldWarningIcon } from '@solar-icons/react-native/linear/shield-warning';
import { View } from 'react-native';

import { Icon } from '@/components/ui/icon';
import { Text } from '@/components/ui/text';
import { t } from '@/i18n';

/** Compact form for the sticky footer on result screens, so it is always on screen. */
export function SafetyLine() {
  return (
    <View className="flex-row items-start gap-2">
      <Icon as={ShieldWarningIcon} size={20} className="mt-0.5 text-foreground" />
      <Text className="flex-1 font-sans-medium text-caption text-foreground">{t('result.safety')}</Text>
    </View>
  );
}

export function SafetyNote() {
  return (
    <View className="flex-row gap-3 rounded-lg bg-secondary p-4">
      <Icon as={ShieldWarningIcon} className="text-foreground" />
      <Text className="flex-1 font-sans-medium">{t('result.safety')}</Text>
    </View>
  );
}
