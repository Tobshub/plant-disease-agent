import labelsJson from '../../assets/data/labels.json';
import manifestJson from '../../assets/data/manifest.json';
import kbJson from '../../assets/data/disease_info.json';
import { getEntry, splitLabel, validateCoverage, type KnowledgeBase, type KnowledgeEntry } from '@/core/knowledge';

export const classes: readonly string[] = labelsJson.classes;
export const knowledge = kbJson as KnowledgeBase;
export const assetManifest = manifestJson;
export const coverage = validateCoverage(knowledge, classes);

export function entryFor(label: string): KnowledgeEntry {
  return getEntry(knowledge, label);
}

export interface CropGroup {
  crop: string;
  labels: string[];
}

/** Labels grouped by crop, in labels.json order, healthy first within a crop. */
export function cropGroups(): CropGroup[] {
  const groups = new Map<string, string[]>();
  for (const label of classes) {
    const crop = entryFor(label).plant || splitLabel(label)[0];
    if (!groups.has(crop)) groups.set(crop, []);
    groups.get(crop)!.push(label);
  }
  return [...groups].map(([crop, labels]) => ({
    crop,
    labels: [...labels].sort((a, b) => Number(!!entryFor(b).is_healthy) - Number(!!entryFor(a).is_healthy)),
  }));
}

export const crops = cropGroups().map((g) => g.crop);

/** "Cassava Mosaic Disease" stays, plain "Healthy" stays; used for titles. */
export function conditionName(label: string) {
  return entryFor(label).condition;
}
