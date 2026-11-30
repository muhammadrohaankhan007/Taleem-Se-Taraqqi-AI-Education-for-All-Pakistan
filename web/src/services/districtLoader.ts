import type { DistrictProfile, ProvinceProfile } from '../schemas/districtSchema';

const districtModules = import.meta.glob('../data/districts/*.json');
const provinceModules = import.meta.glob('../data/provinces/*.json');

export async function loadDistrictProfile(districtId: string): Promise<DistrictProfile | null> {
  const key = `../data/districts/${districtId}.json`;
  const loader = districtModules[key];
  if (!loader) return null;
  const mod = (await loader()) as { default: DistrictProfile };
  return mod.default;
}

export async function loadProvinceProfile(provinceId: string): Promise<ProvinceProfile | null> {
  const key = `../data/provinces/${provinceId}.json`;
  const loader = provinceModules[key];
  if (!loader) return null;
  const mod = (await loader()) as { default: ProvinceProfile };
  return mod.default;
}

const FEEDBACK_KEY = 'tst_data_corrections_v1';

export interface DataCorrectionFeedback {
  districtId: string;
  provinceId: string;
  note: string;
  createdAt: string;
}

export function saveDataCorrectionFeedback(entry: Omit<DataCorrectionFeedback, 'createdAt'>): void {
  try {
    const raw = localStorage.getItem(FEEDBACK_KEY);
    const list: DataCorrectionFeedback[] = raw ? JSON.parse(raw) : [];
    list.push({ ...entry, createdAt: new Date().toISOString() });
    localStorage.setItem(FEEDBACK_KEY, JSON.stringify(list));
  } catch {
    // non-fatal
  }
}
