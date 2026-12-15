import { File, Paths } from 'expo-file-system';

// Tiny local settings file. Nothing here leaves the phone.
interface Prefs {
  welcomeDone?: boolean;
}

function file() {
  return new File(Paths.document, 'leafwise-prefs.json');
}

export async function readPrefs(): Promise<Prefs> {
  try {
    const f = file();
    if (!f.exists) return {};
    return JSON.parse(await f.text()) as Prefs;
  } catch {
    return {};
  }
}

export async function writePrefs(patch: Prefs): Promise<void> {
  try {
    const next = { ...(await readPrefs()), ...patch };
    const f = file();
    if (!f.exists) f.create();
    f.write(JSON.stringify(next));
  } catch {
    // Losing this only means the welcome screens show again
  }
}
