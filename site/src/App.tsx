import { useEffect } from 'react';
import { Layout } from './components/Layout';
import { content } from './content';
import { useRoute, type Page } from './lib/router';
import { HomePage } from './pages/Home';
import { InstallPage } from './pages/Install';
import { GuidePage } from './pages/Guide';
import { ScenariosPage } from './pages/Scenarios';
import { FaqPage } from './pages/Faq';

function PageFor({ lang, page }: { lang: 'en' | 'cs'; page: Page }) {
  if (page === 'install') return <InstallPage lang={lang} />;
  if (page === 'guide') return <GuidePage lang={lang} />;
  if (page === 'scenarios') return <ScenariosPage lang={lang} />;
  if (page === 'faq') return <FaqPage lang={lang} />;
  return <HomePage lang={lang} />;
}

export function App() {
  const { lang, page } = useRoute();
  const t = content[lang];

  useEffect(() => {
    document.documentElement.lang = lang;
    const label = { home: t.nav.home, install: t.nav.install, guide: t.nav.guide, scenarios: t.nav.scenarios, faq: t.nav.faq }[page];
    document.title = page === 'home' ? t.meta.title : `${label} · legalskills-lite`;
    const description = document.querySelector('meta[name="description"]');
    if (description) description.setAttribute('content', t.meta.description);
  }, [lang, page, t]);

  return (
    <Layout lang={lang} page={page}>
      <div key={`${lang}:${page}`}>
        <PageFor lang={lang} page={page} />
      </div>
    </Layout>
  );
}
