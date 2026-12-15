import { AltArrowLeftIcon } from '@solar-icons/react-native/linear/alt-arrow-left';
import { router } from 'expo-router';
import * as React from 'react';
import { ScrollView, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

import { Button } from '@/components/ui/button';
import { Icon } from '@/components/ui/icon';
import { Text } from '@/components/ui/text';
import { t } from '@/i18n';
import { cn } from '@/lib/utils';

interface ScreenProps {
  children: React.ReactNode;
  /** Sticky actions at the bottom, inside the thumb zone. */
  footer?: React.ReactNode;
  back?: boolean | (() => void);
  /** Set when a tab bar sits below, so the bottom safe area is not added twice. */
  inTabs?: boolean;
  contentClassName?: string;
  /** Centre short content vertically instead of leaving an empty band below it. */
  center?: boolean;
}

export function Screen({ children, footer, back, inTabs, contentClassName, center }: ScreenProps) {
  const onBack = typeof back === 'function' ? back : () => (router.canGoBack() ? router.back() : router.replace('/'));
  return (
    <SafeAreaView className="flex-1 bg-background" edges={inTabs ? ['top'] : ['top', 'bottom']}>
      {back ? (
        <View className="h-14 flex-row items-center px-2">
          <Button variant="ghost" size="sm" onPress={onBack} accessibilityLabel={t('common.back')} className="gap-1 px-3">
            <Icon as={AltArrowLeftIcon} />
            <Text className="font-sans-medium">{t('common.back')}</Text>
          </Button>
        </View>
      ) : null}
      <ScrollView className="flex-1" contentContainerClassName={cn('px-6 pb-8', back ? 'pt-2' : 'pt-6', center && 'flex-grow justify-center', contentClassName)}>
        {children}
      </ScrollView>
      {footer ? <View className="gap-3 border-t border-border bg-background px-6 pb-4 pt-4">{footer}</View> : null}
    </SafeAreaView>
  );
}
