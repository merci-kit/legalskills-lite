import { en } from './en';
import { cs } from './cs';

export type Lang = 'en' | 'cs';
export type Content = typeof en;

export const content: Record<Lang, Content> = { en, cs };
