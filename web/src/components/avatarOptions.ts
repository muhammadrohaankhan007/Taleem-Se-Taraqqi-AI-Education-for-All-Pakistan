export type AvatarId =
  | 'student-girl'
  | 'student-boy'
  | 'woman-learner'
  | 'farmer'
  | 'artisan'
  | 'elder';

export interface AvatarOption {
  id: AvatarId;
  labelKey:
    | 'avatarGirl'
    | 'avatarBoy'
    | 'avatarWoman'
    | 'avatarFarmer'
    | 'avatarArtisan'
    | 'avatarElder';
}

export const AVATAR_OPTIONS: AvatarOption[] = [
  { id: 'student-girl', labelKey: 'avatarGirl' },
  { id: 'student-boy', labelKey: 'avatarBoy' },
  { id: 'woman-learner', labelKey: 'avatarWoman' },
  { id: 'farmer', labelKey: 'avatarFarmer' },
  { id: 'artisan', labelKey: 'avatarArtisan' },
  { id: 'elder', labelKey: 'avatarElder' },
];

export const DEFAULT_AVATAR_ID: AvatarId = 'student-girl';
