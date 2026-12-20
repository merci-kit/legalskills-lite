import { Badge, Button, Card, CardDescription, CardHeader, CardTitle, Typography } from 'merci-ui';
import { content, type Lang } from '../content';
import { href } from '../lib/router';
import { BrandText, CtaBand, CopyBlock, FeatureCard, Section, SectionHead } from '../components/ui';

const VERDICT_TONE = ['success', 'warning', 'danger'];

export function HomePage({ lang }: { lang: Lang }) {
  const t = content[lang];
  const h = t.hero;

  return (
    <>
      <section className="home-hero">
        <div className="wrap hero-center">
          <span className="hero-pill">
            <span className="hero-dot" aria-hidden="true" />
            {h.badge}
          </span>
          <Typography variant="h1" as="h1" className="hero-title">
            {h.titleLead} <span className="grad-text">{h.titleAccent}</span>
          </Typography>
          <Typography variant="lead" tone="secondary" className="hero-sub">
            <BrandText text={h.lead} />
          </Typography>
          <div className="hero-cta is-center">
            <Button asChild size="lg" className="btn-glow">
              <a href={href(lang, 'install')}>
                {h.primary} <span aria-hidden="true">→</span>
              </a>
            </Button>
            <Button asChild size="lg" variant="outline">
              <a href={href(lang, 'guide')}>{h.secondary}</a>
            </Button>
          </div>
          <div className="chip-row">
            {h.chips.map((chip) => (
              <span key={chip} className="tag-pill">
                {chip}
              </span>
            ))}
          </div>
          <Typography variant="caption" className="hero-note">
            {h.note}
          </Typography>
        </div>
      </section>

      <section className="preview-section">
        <div className="wrap">
          <div className="preview-grid">
            <div className="preview-panel">
              <div className="preview-panel-head">
                <span className="kicker">{t.home.quickTitle}</span>
              </div>
              <Typography variant="body" tone="secondary" className="preview-lead">
                {t.home.quickLead}
              </Typography>
              <CopyBlock label={t.home.quickTitle} text={t.home.quickCode} />
            </div>

            <div className="preview-panel terminal-panel">
              <div className="preview-panel-head">
                <span className="kicker">{t.guide.verdictsTitle}</span>
                <span className="terminal-tag">lite.py</span>
              </div>
              <div className="verdict-list">
                {t.guide.verdicts.map((verdict, index) => (
                  <div key={verdict.name} className={`verdict-card tone-${VERDICT_TONE[index % 3]}`}>
                    <div className="verdict-head">
                      <code>{verdict.name}</code>
                      <span className="verdict-dot" aria-hidden="true" />
                    </div>
                    <Typography variant="body" tone="secondary">
                      {verdict.body}
                    </Typography>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>

      <Section>
        <SectionHead center kicker={t.home.whatKicker} title={t.home.whatTitle} lead={t.home.whatLead} />
        <div className="grid grid-3">
          {t.home.features.map((feature, index) => (
            <FeatureCard key={feature.title} icon={feature.icon} title={feature.title} body={feature.body} index={index} />
          ))}
        </div>
      </Section>

      <Section className="section-alt">
        <SectionHead center title={t.home.flowTitle} lead={t.home.flowLead} />
        <div className="flow-grid">
          {t.home.flow.map((phase) => (
            <div key={phase.n} className="flow-card">
              <span className="flow-n">{phase.n}</span>
              <Typography variant="h4" as="h3">
                {phase.title}
              </Typography>
              <Typography variant="body" tone="secondary">
                {phase.body}
              </Typography>
            </div>
          ))}
        </div>
      </Section>

      <Section>
        <SectionHead center title={t.home.modesTitle} lead={t.home.modesLead} />
        <div className="grid grid-2">
          {t.home.modes.map((mode) => (
            <Card key={mode.tag} className="mode-card">
              <CardHeader>
                <Badge variant="info" pill>
                  {mode.tag}
                </Badge>
                <CardTitle as="h3">{mode.title}</CardTitle>
                <CardDescription>{mode.body}</CardDescription>
              </CardHeader>
            </Card>
          ))}
        </div>
      </Section>

      <CtaBand
        title={t.home.ctaTitle}
        body={t.home.ctaBody}
        primary={{ label: t.home.ctaPrimary, href: href(lang, 'install') }}
        secondary={{ label: t.home.ctaSecondary, href: href(lang, 'scenarios') }}
      />
    </>
  );
}
