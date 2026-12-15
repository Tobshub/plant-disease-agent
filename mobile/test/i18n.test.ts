import { en } from '../src/i18n/en';

jest.mock('expo-localization', () => ({ getLocales: () => [{ languageCode: 'en' }] }));

// eslint-disable-next-line import/first
import { t } from '../src/i18n';

describe('strings', () => {
  it('has a title and a fix for every quality reason', () => {
    for (const r of ['too_small', 'too_dark', 'too_bright', 'low_contrast', 'too_blurry', 'not_a_leaf']) {
      expect(Object.keys(en)).toContain(`refused.${r}.title`);
      expect(Object.keys(en)).toContain(`refused.${r}.fix`);
    }
  });

  it('has a label for every severity used by the knowledge base', () => {
    for (const s of ['none', 'low', 'moderate', 'high']) expect(Object.keys(en)).toContain(`severity.${s}`);
  });

  it('fills placeholders', () => {
    expect(t('result.match', { percent: 85 })).toBe('85% match');
  });

  it('keeps the safety line word for word', () => {
    expect(t('result.safety')).toBe(
      'Guidance, not a diagnosis. For serious or spreading problems, talk to an extension officer.',
    );
  });

  it('has no exclamation marks or hype words', () => {
    for (const v of Object.values(en)) {
      expect(v).not.toMatch(/!|seamless|supercharge|unlock|magic|AI-powered/i);
    }
  });
});
