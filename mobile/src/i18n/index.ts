import { getLocales } from 'expo-localization';

import { en, type StringKey } from './en';

type Dictionary = Partial<Record<StringKey, string>>;

// Add a language by creating e.g. ./yo.ts with the same keys and listing it here.
// Missing keys fall back to English.
const dictionaries: Record<string, Dictionary> = { en };

function pickLocale(): string {
  try {
    for (const l of getLocales()) {
      if (l.languageCode && dictionaries[l.languageCode]) return l.languageCode;
    }
  } catch {
    // getLocales can throw in tests or unusual environments
  }
  return 'en';
}

let locale = pickLocale();

export function setLocale(code: string) {
  locale = dictionaries[code] ? code : 'en';
}

export function getLocale() {
  return locale;
}

export function t(key: StringKey, vars?: Record<string, string | number>): string {
  const template = dictionaries[locale]?.[key] ?? en[key];
  if (!vars) return template;
  return template.replace(/\{(\w+)\}/g, (m, name: string) => (name in vars ? String(vars[name]) : m));
}

export type { StringKey };
