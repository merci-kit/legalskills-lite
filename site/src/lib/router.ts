import { useEffect, useState } from 'react';
import type { Lang } from '../content';

export const PAGES = ['home', 'install', 'guide', 'scenarios', 'faq'] as const;
export type Page = (typeof PAGES)[number];

export interface Route {
  lang: Lang;
  page: Page;
}

function detectLang(): Lang {
  if (typeof navigator !== 'undefined' && navigator.language.toLowerCase().startsWith('cs')) return 'cs';
  return 'en';
}

export function parseHash(hash: string): Route {
  const parts = hash.replace(/^#\/?/, '').split('/').filter(Boolean);
  let lang = detectLang();
  if (parts[0] === 'en' || parts[0] === 'cs') lang = parts.shift() as Lang;
  const page = (PAGES as readonly string[]).includes(parts[0] ?? '') ? (parts[0] as Page) : 'home';
  return { lang, page };
}

export function href(lang: Lang, page: Page) {
  return `#/${lang}/${page === 'home' ? '' : page}`;
}

export function useRoute(): Route {
  const [route, setRoute] = useState(() => parseHash(typeof location === 'undefined' ? '' : location.hash));

  useEffect(() => {
    const onChange = () => setRoute(parseHash(location.hash));
    window.addEventListener('hashchange', onChange);
    return () => window.removeEventListener('hashchange', onChange);
  }, []);

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [route.lang, route.page]);

  return route;
}
