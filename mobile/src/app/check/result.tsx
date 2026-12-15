import { CheckCircleIcon } from '@solar-icons/react-native/linear/check-circle';
import { CloseCircleIcon } from '@solar-icons/react-native/linear/close-circle';
import { DangerTriangleIcon } from '@solar-icons/react-native/linear/danger-triangle';
import { QuestionCircleIcon } from '@solar-icons/react-native/linear/question-circle';
import { router, useLocalSearchParams } from 'expo-router';
import * as React from 'react';
import { View } from 'react-native';

import { Bullets } from '@/components/bullets';
import { PhotoFrame } from '@/components/photo-frame';
import { percent, ScoreRail, ThresholdCaption, type RailTone } from '@/components/score-rail';
import { SafetyLine } from '@/components/safety-note';
import { Screen } from '@/components/screen';
import { Section } from '@/components/section';
import { Button } from '@/components/ui/button';
import { Icon } from '@/components/ui/icon';
import { Text } from '@/components/ui/text';
import { DEFAULT_THRESHOLDS, type Decision, type Prediction } from '@/core/decide';
import type { QualityReason } from '@/core/quality';
import { entryFor } from '@/data';
import { demoState } from '@/engine/demo';
import { pickPhoto } from '@/engine/photo';
import { t, type StringKey } from '@/i18n';
import { cn } from '@/lib/utils';
import { setCheck, useCheck, type Photo } from '@/state/check';

const THRESHOLD = DEFAULT_THRESHOLDS.minimumConfidence;

function StatusLine({ icon, label, className }: { icon: typeof CheckCircleIcon; label: string; className: string }) {
  return (
    <View className="flex-row items-center gap-2">
      <Icon as={icon} className={className} />
      <Text className={cn('font-sans-semibold text-lead', className)}>{label}</Text>
    </View>
  );
}

function severityText(label: string, reported = false) {
  const s = entryFor(label).severity;
  if (!s) return null;
  const text = t(`severity.${s}` as StringKey);
  return reported ? t('severity.reported', { severity: text }) : text;
}

function Candidate({ p, tone }: { p: Prediction; tone: RailTone }) {
  const e = entryFor(p.label);
  return (
    <View className="gap-2">
      <View className="flex-row items-baseline justify-between gap-4">
        <Text className="flex-1">
          {e.plant}, {e.condition}
        </Text>
        <Text className="font-sans-medium" style={{ fontVariant: ['tabular-nums'] }}>
          {percent(p.confidence)}%
        </Text>
      </View>
      <ScoreRail value={p.confidence} threshold={THRESHOLD} tone={tone} showMarker={false} thin />
    </View>
  );
}

function Guidance({ label, possible }: { label: string; possible?: boolean }) {
  const e = entryFor(label);
  return (
    <View className="gap-8">
      <Section title={t('result.whatItIs')}>
        <Text>{e.summary}</Text>
      </Section>
      {e.common_signs.length ? (
        <Section title={t('result.signs')}>
          <Bullets items={e.common_signs} />
        </Section>
      ) : null}
      <Section title={t(possible ? 'result.possibleActions' : 'result.actions')}>
        <Bullets items={e.recommended_actions} />
      </Section>
      <Text variant="caption">{e.disclaimer}</Text>
    </View>
  );
}

function Clear({ d, photo }: { d: Decision; photo: Photo }) {
  const top = d.predictions[0];
  const e = entryFor(top.label);
  const sev = severityText(top.label);
  return (
    <View className="gap-8">
      <PhotoFrame photo={photo} height={184} />
      <View className="gap-3">
        <StatusLine icon={CheckCircleIcon} label={t('result.clear.status')} className="text-primary" />
        <View className="gap-1">
          <Text variant="caption">{e.plant}</Text>
          <Text variant="display">{e.condition}</Text>
        </View>
        {sev ? <Text className="font-sans-medium">{sev}</Text> : null}
      </View>
      <View className="gap-3">
        <Text variant="figure" style={{ fontVariant: ['tabular-nums'] }}>
          {t('result.match', { percent: percent(top.confidence) })}
        </Text>
        <ScoreRail value={top.confidence} threshold={THRESHOLD} tone="clear" />
        <ThresholdCaption threshold={THRESHOLD} />
      </View>
      <Guidance label={top.label} />
      {d.predictions.length > 1 ? (
        <Section title={t('result.others')}>
          <View className="gap-4">
            {d.predictions.slice(1).map((p) => (
              <Candidate key={p.label} p={p} tone="neutral" />
            ))}
          </View>
        </Section>
      ) : null}
    </View>
  );
}

function CloseCall({ d, photo }: { d: Decision; photo: Photo }) {
  const [a, b] = d.predictions;
  const sev = entryFor(a.label).severity === 'none' ? null : severityText(a.label, true);
  return (
    <View className="gap-8">
      <PhotoFrame photo={photo} height={184} />
      <View className="gap-3">
        <StatusLine icon={DangerTriangleIcon} label={t('result.close.status')} className="text-caution" />
        <Text variant="title">{t('result.close.title')}</Text>
        <Text variant="lead">{t('result.close.body', { gap: percent(d.topTwoMargin) })}</Text>
      </View>
      <View className="gap-4 rounded-lg border-2 border-caution p-4">
        <Candidate p={a} tone="caution" />
        <Text variant="caption">{t('result.close.or')}</Text>
        <Candidate p={b} tone="caution" />
      </View>
      {sev ? <Text className="font-sans-medium">{sev}</Text> : null}
      <Guidance label={a.label} possible />
    </View>
  );
}

function Unsure({ d, photo }: { d: Decision; photo: Photo }) {
  const top = d.predictions[0];
  return (
    <View className="gap-8">
      <PhotoFrame photo={photo} height={184} />
      <View className="gap-3">
        <StatusLine icon={QuestionCircleIcon} label={t('result.unsure.status')} className="text-muted-foreground" />
        <Text variant="title">{t('result.unsure.title')}</Text>
        <Text variant="lead">
          {t('result.unsure.body', { percent: percent(top.confidence), needed: percent(THRESHOLD) })}
        </Text>
      </View>
      <View className="gap-3">
        <ScoreRail value={top.confidence} threshold={THRESHOLD} tone="neutral" />
        <ThresholdCaption threshold={THRESHOLD} />
      </View>
      <Section title={t('result.unsure.tips')}>
        <Bullets items={[t('result.unsure.tip.light'), t('result.unsure.tip.frame'), t('result.unsure.tip.crop')]} />
      </Section>
      <Section title={t('result.unsure.guesses')}>
        <View className="gap-4">
          {d.predictions.map((p) => (
            <Candidate key={p.label} p={p} tone="neutral" />
          ))}
        </View>
      </Section>
    </View>
  );
}

function Refused({ reasons, photo }: { reasons: QualityReason[]; photo: Photo }) {
  return (
    <View className="gap-8">
      <PhotoFrame photo={photo} height={184} dim />
      <View className="gap-3">
        <StatusLine icon={CloseCircleIcon} label={t('refused.status')} className="text-destructive" />
        <Text variant="title">{t('refused.title')}</Text>
        <Text variant="lead">{t('refused.body')}</Text>
      </View>
      <View className="gap-6">
        {reasons.map((r) => (
          <View key={r} className="gap-1 border-l-4 border-destructive pl-4">
            <Text variant="heading">{t(`refused.${r}.title` as StringKey)}</Text>
            <Text>{t(`refused.${r}.fix` as StringKey)}</Text>
          </View>
        ))}
      </View>
    </View>
  );
}

export default function Result() {
  const { demo } = useLocalSearchParams<{ demo?: string }>();
  React.useEffect(() => {
    const d = demoState(demo);
    if (d) setCheck(d);
  }, [demo]);
  const { photo, result } = useCheck();
  if (!photo || !result) return null;

  const retake = async () => {
    const out = await pickPhoto(photo.source).catch(() => null);
    if (out?.kind === 'photo') {
      setCheck({ photo: out.photo });
      router.replace('/check/preview');
    }
  };
  const home = () => router.replace('/');

  const decided = result.kind === 'decided' ? result.decision : null;
  const clear = decided?.status === 'accepted';
  const footer =
    clear || decided?.status === 'ambiguous' ? (
      <>
        <SafetyLine />
        <Button onPress={home}>
          <Text>{t('result.again')}</Text>
        </Button>
        <Button
          variant="outline"
          onPress={() => router.push({ pathname: '/condition/[label]', params: { label: decided!.predictions[0].label } })}
        >
          <Text>{t('result.guide')}</Text>
        </Button>
      </>
    ) : (
      <>
        {result.kind === 'decided' ? <SafetyLine /> : null}
        <Button onPress={retake}>
          <Text>{t('result.retake')}</Text>
        </Button>
        <Button variant="outline" onPress={home}>
          <Text>{t('result.again')}</Text>
        </Button>
      </>
    );

  return (
    <Screen back={home} footer={footer}>
      {result.kind === 'refused' ? (
        <Refused reasons={result.quality.reasons} photo={photo} />
      ) : result.decision.status === 'accepted' ? (
        <Clear d={result.decision} photo={photo} />
      ) : result.decision.status === 'ambiguous' ? (
        <CloseCall d={result.decision} photo={photo} />
      ) : (
        <Unsure d={result.decision} photo={photo} />
      )}
    </Screen>
  );
}
