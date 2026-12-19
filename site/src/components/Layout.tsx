import { useEffect, useState, type ReactNode } from 'react';
import {
  Button,
  Icon,
  Navigation,
  NavigationActions,
  NavigationBrand,
  NavigationLink,
  NavigationMenu,
  Panel,
  Typography,
  useTheme
} from 'merci-ui';
import { content, type Lang } from '../content';
import { href, PAGES, type Page } from '../lib/router';

export function Layout({ lang, page, children }: { lang: Lang; page: Page; children: ReactNode }) {
  const t = content[lang];
  const { resolvedTheme, setTheme } = useTheme();
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    setMenuOpen(false);
  }, [lang, page]);

  const themeTarget = resolvedTheme === 'dark' ? 'light' : 'dark';
  const navLabels: Record<Page, string> = {
    home: t.nav.home,
    install: t.nav.install,
    guide: t.nav.guide,
    scenarios: t.nav.scenarios,
    faq: t.nav.faq
  };

  return (
    <>
      <a className="skip-link" href="#main">
        {lang === 'cs' ? 'Přeskočit na obsah' : 'Skip to content'}
      </a>
      <Navigation
        sticky
        className="site-nav"
        containerClassName="site-nav-inner"
        aria-label={lang === 'cs' ? 'Hlavní navigace' : 'Main navigation'}
      >
        <NavigationBrand href={href(lang, 'home')} className="nav-brand">
          <span className="brand-mark" aria-hidden="true">
            <Icon name="shield" size={20} />
          </span>
          <span>
            legalskills<b>-lite</b>
          </span>
        </NavigationBrand>
        <NavigationMenu className="site-nav-menu">
          {PAGES.map((item) => (
            <NavigationLink key={item} href={href(lang, item)} aria-current={page === item ? 'page' : undefined}>
              {navLabels[item]}
            </NavigationLink>
          ))}
        </NavigationMenu>
        <NavigationActions className="site-nav-actions">
          <span className="lang-toggle" role="group" aria-label={t.nav.language}>
            <a
              href={href('cs', page)}
              className={lang === 'cs' ? 'lang-link is-on' : 'lang-link'}
              hrefLang="cs"
              aria-current={lang === 'cs' ? 'true' : undefined}
            >
              CS
            </a>
            <a
              href={href('en', page)}
              className={lang === 'en' ? 'lang-link is-on' : 'lang-link'}
              hrefLang="en"
              aria-current={lang === 'en' ? 'true' : undefined}
            >
              EN
            </a>
          </span>
          <Button
            type="button"
            size="icon"
            variant="ghost"
            aria-label={themeTarget === 'light' ? t.nav.themeToLight : t.nav.themeToDark}
            onClick={() => setTheme(themeTarget)}
          >
            <Icon name={resolvedTheme === 'dark' ? 'sun' : 'moon'} size={18} />
          </Button>
          <Button asChild size="sm" className="nav-cta">
            <a href={href(lang, 'install')}>{t.nav.cta}</a>
          </Button>
          <Button
            type="button"
            size="icon"
            variant="ghost"
            className="menu-toggle"
            aria-label={menuOpen ? t.nav.close : t.nav.menu}
            aria-expanded={menuOpen}
            onClick={() => setMenuOpen((value) => !value)}
          >
            <Icon name={menuOpen ? 'x' : 'menu'} size={20} />
          </Button>
        </NavigationActions>
      </Navigation>

      {menuOpen ? (
        <div className="mobile-menu">
          <div className="wrap">
            <Panel variant="glass" elevation="lg" radius="large" className="mobile-menu-panel">
              <nav aria-label={t.nav.menu} className="mobile-menu-links">
                {PAGES.map((item) => (
                  <a key={item} href={href(lang, item)} aria-current={page === item ? 'page' : undefined}>
                    {navLabels[item]}
                  </a>
                ))}
              </nav>
              <div className="mobile-lang" role="group" aria-label={t.nav.language}>
                <a href={href('cs', page)} className={lang === 'cs' ? 'lang-link is-on' : 'lang-link'} hrefLang="cs">
                  Čeština
                </a>
                <a href={href('en', page)} className={lang === 'en' ? 'lang-link is-on' : 'lang-link'} hrefLang="en">
                  English
                </a>
              </div>
              <Button asChild>
                <a href={href(lang, 'install')}>{t.nav.cta}</a>
              </Button>
            </Panel>
          </div>
        </div>
      ) : null}

      <main id="main">{children}</main>

      <footer className="site-footer">
        <div className="wrap">
          <div className="footer-grid">
            <div className="footer-brand">
              <a className="brand" href={href(lang, 'home')}>
                <span className="brand-mark" aria-hidden="true">
                  <Icon name="shield" size={20} />
                </span>
                <span>
                  legalskills<b>-lite</b>
                </span>
              </a>
              <Typography variant="body" tone="secondary">
                {t.footer.tagline}
              </Typography>
              <Typography variant="caption">{t.footer.disclaimer}</Typography>
            </div>
            <div>
              <h3>{t.footer.docsTitle}</h3>
              {PAGES.map((item) => (
                <a key={item} href={href(lang, item)}>
                  {navLabels[item]}
                </a>
              ))}
            </div>
            <div>
              <h3>{t.footer.productTitle}</h3>
              <a href="https://legalskills.cz">{t.footer.fullSuite}</a>
              <a href="https://legalskills.cz">{t.footer.fullSite}</a>
            </div>
            <div>
              <h3>{t.footer.resourcesTitle}</h3>
              <span className="footer-muted">
                {t.footer.licenseLabel}: {t.footer.license}
              </span>
              <span className="footer-muted">{t.footer.builtWith}</span>
            </div>
          </div>
          <div className="footer-bottom">
            <span>© {new Date().getFullYear()} {t.footer.operator}</span>
            <span>{t.footer.disclaimer}</span>
          </div>
        </div>
      </footer>
    </>
  );
}
