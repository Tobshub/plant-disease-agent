import '../../global.css';

import { PortalHost } from '@rn-primitives/portal';
import { useFonts } from 'expo-font';
import { SplashScreen, Stack, ThemeProvider } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import * as React from 'react';
import { View } from 'react-native';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { Text } from '@/components/ui/text';
import { coverage } from '@/data';
import { t } from '@/i18n';
import { NAV_THEME } from '@/lib/theme';

SplashScreen.preventAutoHideAsync().catch(() => {});

export default function RootLayout() {
  const [fontsLoaded, fontError] = useFonts({
    'LeafWise-Regular': require('../../assets/fonts/LeafWise-Regular.ttf'),
    'LeafWise-Medium': require('../../assets/fonts/LeafWise-Medium.ttf'),
    'LeafWise-SemiBold': require('../../assets/fonts/LeafWise-SemiBold.ttf'),
  });
  const ready = fontsLoaded || !!fontError;

  React.useEffect(() => {
    if (ready) SplashScreen.hideAsync().catch(() => {});
  }, [ready]);

  if (!ready) return null;

  return (
    <SafeAreaProvider>
      <ThemeProvider value={NAV_THEME}>
        <StatusBar style="dark" />
        {coverage.ok ? (
          <Stack screenOptions={{ headerShown: false, contentStyle: { backgroundColor: '#FFFFFF' } }}>
            <Stack.Screen name="(tabs)" />
            <Stack.Screen name="welcome" options={{ gestureEnabled: false }} />
            <Stack.Screen name="check/preview" />
            <Stack.Screen name="check/checking" options={{ gestureEnabled: false }} />
            <Stack.Screen name="check/result" />
            <Stack.Screen name="condition/[label]" />
          </Stack>
        ) : (
          <View className="flex-1 justify-center gap-3 bg-background px-6">
            <Text variant="title">{t('broken.title')}</Text>
            <Text>
              {t('broken.body', {
                labels: [...coverage.missingInKnowledgeBase, ...coverage.incompleteEntries].join(', ') || '-',
              })}
            </Text>
          </View>
        )}
        <PortalHost />
      </ThemeProvider>
    </SafeAreaProvider>
  );
}
