import { Book2Icon } from '@solar-icons/react-native/linear/book-2';
import { Home2Icon } from '@solar-icons/react-native/linear/home-2';
import { InfoCircleIcon } from '@solar-icons/react-native/linear/info-circle';
import { Redirect } from 'expo-router';
import { Tabs } from 'expo-router/js-tabs';
import * as React from 'react';

import { t } from '@/i18n';
import { readPrefs } from '@/lib/prefs';
import { COLORS } from '@/lib/theme';

export default function TabsLayout() {
  const [welcomeDone, setWelcomeDone] = React.useState<boolean | null>(null);
  React.useEffect(() => {
    readPrefs().then((p) => setWelcomeDone(!!p.welcomeDone));
  }, []);

  if (welcomeDone === null) return null;
  if (!welcomeDone) return <Redirect href="/welcome" />;

  return (
    <Tabs
      screenOptions={{
        headerShown: false,
        tabBarActiveTintColor: COLORS.primary,
        tabBarInactiveTintColor: COLORS.muted,
        tabBarStyle: { borderTopColor: COLORS.border, borderTopWidth: 1, height: 72, paddingTop: 8 },
        tabBarLabelStyle: { fontFamily: 'LeafWise-Medium', fontSize: 14, marginTop: 2 },
        tabBarItemStyle: { paddingVertical: 4 },
      }}
    >
      <Tabs.Screen
        name="index"
        options={{ title: t('tabs.home'), tabBarIcon: ({ color }) => <Home2Icon size={24} color={String(color)} strokeWidth={1.75} isolated /> }}
      />
      <Tabs.Screen
        name="guide"
        options={{ title: t('tabs.guide'), tabBarIcon: ({ color }) => <Book2Icon size={24} color={String(color)} strokeWidth={1.75} isolated /> }}
      />
      <Tabs.Screen
        name="about"
        options={{ title: t('tabs.about'), tabBarIcon: ({ color }) => <InfoCircleIcon size={24} color={String(color)} strokeWidth={1.75} isolated /> }}
      />
    </Tabs>
  );
}
