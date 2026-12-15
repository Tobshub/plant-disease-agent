import { View } from 'react-native';

import { Text } from '@/components/ui/text';

export function Bullets({ items }: { items: readonly string[] }) {
  return (
    <View className="gap-3">
      {items.map((item) => (
        <View key={item} className="flex-row gap-3">
          <View className="mt-3 h-1.5 w-1.5 rounded-sm bg-foreground" />
          <Text className="flex-1">{item}</Text>
        </View>
      ))}
    </View>
  );
}
