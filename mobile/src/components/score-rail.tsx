import { View } from 'react-native';

import { Text } from '@/components/ui/text';
import { t } from '@/i18n';
import { cn } from '@/lib/utils';

export type RailTone = 'clear' | 'caution' | 'neutral';

const FILL: Record<RailTone, string> = {
  clear: 'bg-primary',
  caution: 'bg-caution',
  neutral: 'bg-muted-foreground',
};

/**
 * How strong the match is, drawn against the line the app uses to decide
 * (65% by default). The marker shows why a result is clear or not.
 */
export function ScoreRail({
  value,
  threshold,
  tone,
  showMarker = true,
  thin = false,
}: {
  value: number;
  threshold: number;
  tone: RailTone;
  showMarker?: boolean;
  thin?: boolean;
}) {
  const pct = Math.max(0, Math.min(1, value)) * 100;
  return (
    <View
      className={cn('relative w-full justify-center', thin ? 'h-2' : 'h-6')}
      accessibilityRole="progressbar"
      accessibilityValue={{ min: 0, max: 100, now: Math.round(pct) }}
    >
      <View className={cn('w-full overflow-hidden rounded-sm bg-secondary', thin ? 'h-2' : 'h-4')}>
        <View className={cn('h-full', FILL[tone])} style={{ width: `${pct}%` }} />
      </View>
      {showMarker ? (
        <View className="absolute bottom-0 top-0 w-1 rounded-sm bg-foreground" style={{ left: `${threshold * 100}%` }} />
      ) : null}
    </View>
  );
}

/** Whole percentages everywhere; anything above 0 but under 1% shows as "<1". */
export function percent(value: number) {
  const p = value * 100;
  if (p > 0 && p < 0.5) return '<1';
  return String(Math.round(p));
}

export function ThresholdCaption({ threshold }: { threshold: number }) {
  return (
    <View className="flex-row items-center gap-2">
      <View className="h-4 w-1 rounded-sm bg-foreground" />
      <Text variant="caption">{t('result.needed', { percent: percent(threshold) })}</Text>
    </View>
  );
}
