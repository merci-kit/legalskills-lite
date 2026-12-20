import { useState, type ReactNode } from 'react';
import { Button, Icon, Panel, Typography, type IconName } from 'merci-ui';

export function BrandText({ text }: { text: string }) {
  const parts = text.split(/(legalskills-lite)/g);
  return (
    <span>
      {parts.map((part, index) =>
        part === 'legalskills-lite' ? (
          <span key={index} className="brand-inline">
            {part}
          </span>
        ) : (
          part
        )
      )}
    </span>
  );
}

export function Section({
  id,
  children,
  className = '',
  narrow = false
}: {
  id?: string;
  children: ReactNode;
  className?: string;
  narrow?: boolean;
}) {
  return (
    <section id={id} className={`site-section ${className}`}>
      <div className={`wrap${narrow ? ' wrap-narrow' : ''}`}>{children}</div>
    </section>
  );
}

export function SectionHead({
  kicker,
  title,
  lead,
  center = false
}: {
  kicker?: string;
  title: ReactNode;
  lead?: ReactNode;
  center?: boolean;
}) {
  return (
    <div className={`section-head${center ? ' is-center' : ''}`}>
      {kicker ? <span className="kicker">{kicker}</span> : null}
      <Typography variant="h2" as="h2" className="section-title">
        {title}
      </Typography>
      {lead ? (
        <Typography variant="lead" tone="secondary" className="section-lead">
          {lead}
        </Typography>
      ) : null}
    </div>
  );
}

export function PageHero({
  kicker,
  title,
  lead,
  badge,
  actions,
  children
}: {
  kicker?: string;
  title: ReactNode;
  lead?: ReactNode;
  badge?: string;
  actions?: ReactNode;
  children?: ReactNode;
}) {
  return (
    <section className="page-hero">
      <div className="wrap">
        {kicker || badge ? (
          <div className="hero-badges">
            <span className="hero-pill">
              <span className="hero-dot" aria-hidden="true" />
              {badge ? `${badge} · ` : ''}
              {kicker}
            </span>
          </div>
        ) : null}
        <Typography variant="h1" as="h1" className="page-title">
          {title}
        </Typography>
        {lead ? (
          <Typography variant="lead" className="page-lead">
            {lead}
          </Typography>
        ) : null}
        {actions ? <div className="hero-cta mt-4">{actions}</div> : null}
        {children}
      </div>
    </section>
  );
}

export function CheckList({
  items,
  variant = 'check',
  className = ''
}: {
  items: string[];
  variant?: 'check' | 'x';
  className?: string;
}) {
  return (
    <ul className={`check-list is-${variant} ${className}`}>
      {items.map((item) => (
        <li key={item}>
          <span className="check-icon" aria-hidden="true">
            <Icon name={variant === 'check' ? 'check' : 'x'} size={15} />
          </span>
          <span>{item}</span>
        </li>
      ))}
    </ul>
  );
}

export function CopyBlock({ label, text }: { label: string; text: string }) {
  const [copied, setCopied] = useState(false);
  const copy = async () => {
    try {
      await navigator.clipboard?.writeText(text);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1600);
    } catch {
      /* clipboard unavailable: keep the text selectable */
    }
  };
  return (
    <div className="copy-block">
      <div className="copy-head">
        <span className="copy-lights" aria-hidden="true">
          <span />
          <span />
          <span />
        </span>
        <span className="copy-label">{label}</span>
        <Button type="button" size="sm" variant="ghost" onClick={copy} aria-label={label}>
          {copied ? '✓' : '⧉'}
        </Button>
      </div>
      <pre>
        <code>{text}</code>
      </pre>
    </div>
  );
}

export function FeatureCard({
  icon,
  title,
  body,
  index = 0
}: {
  icon: string;
  title: string;
  body: string;
  index?: number;
}) {
  return (
    <div className={`feature-card hue-${index % 6}`}>
      <span className="card-icon" aria-hidden="true">
        <Icon name={icon as IconName} size={22} />
      </span>
      <Typography variant="h4" as="h3" className="feature-title">
        {title}
      </Typography>
      <Typography variant="body" tone="secondary">
        {body}
      </Typography>
    </div>
  );
}

export function CtaBand({
  title,
  body,
  primary,
  secondary
}: {
  title: string;
  body: string;
  primary?: { label: string; href: string };
  secondary?: { label: string; href: string };
}) {
  return (
    <section className="site-section cta-section">
      <div className="wrap">
        <Panel variant="glass" elevation="lg" radius="large" className="cta-band">
          <Typography variant="h2" as="h2" className="cta-title">
            {title}
          </Typography>
          <Typography variant="lead" tone="secondary">
            <BrandText text={body} />
          </Typography>
          {primary || secondary ? (
            <div className="hero-cta">
              {primary ? (
                <Button asChild size="lg" className="btn-glow">
                  <a href={primary.href}>{primary.label}</a>
                </Button>
              ) : null}
              {secondary ? (
                <Button asChild size="lg" variant="glass">
                  <a href={secondary.href}>{secondary.label}</a>
                </Button>
              ) : null}
            </div>
          ) : null}
        </Panel>
      </div>
    </section>
  );
}
