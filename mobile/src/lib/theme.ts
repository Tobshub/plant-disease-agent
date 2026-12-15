import { DefaultTheme, type Theme } from 'expo-router';

// Plain values for places NativeWind classes cannot reach (navigation, SVG, icons).
export const COLORS = {
  background: '#FFFFFF',
  foreground: '#0F1411',
  muted: '#494F4B',
  border: '#CDD2CF',
  surface: '#F1F4F2',
  primary: '#1D5C38',
  primaryForeground: '#FFFFFF',
  caution: '#855400',
  destructive: '#B42318',
} as const;

export const NAV_THEME: Theme = {
  ...DefaultTheme,
  colors: {
    ...DefaultTheme.colors,
    background: COLORS.background,
    border: COLORS.border,
    card: COLORS.background,
    notification: COLORS.destructive,
    primary: COLORS.primary,
    text: COLORS.foreground,
  },
};
