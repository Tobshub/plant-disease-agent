// Web is only used to preview the UI. Settings live in localStorage there.
interface Prefs {
  welcomeDone?: boolean;
}
const KEY = 'leafwise-prefs';

export async function readPrefs(): Promise<Prefs> {
  try {
    return JSON.parse(globalThis.localStorage?.getItem(KEY) ?? '{}') as Prefs;
  } catch {
    return {};
  }
}

export async function writePrefs(patch: Prefs): Promise<void> {
  try {
    globalThis.localStorage?.setItem(KEY, JSON.stringify({ ...(await readPrefs()), ...patch }));
  } catch {
    // ignore
  }
}
