import { Alert, Badge, Typography } from 'merci-ui';
import { content, type Lang } from '../content';
import { CheckList, CopyBlock, PageHero, Section, SectionHead } from '../components/ui';

export function InstallPage({ lang }: { lang: Lang }) {
  const t = content[lang];
  const d = t.install;

  return (
    <>
      <PageHero kicker={d.kicker} title={d.title} lead={d.lead} />

      <Section>
        <SectionHead title={d.promptTitle} lead={d.promptLead} />
        <CopyBlock label={d.promptTitle} text={d.prompt} />
        <Typography variant="body" tone="secondary" className="note">
          {d.promptNote}
        </Typography>
      </Section>

      <Section className="section-alt">
        <SectionHead title={d.whatTitle} />
        <CheckList items={d.what} />
      </Section>

      <Section>
        <SectionHead title={d.hostsTitle} lead={d.hostsLead} />
        <div className="host-list">
          {d.hosts.map((host) => (
            <div key={host.id} className="host-row">
              <strong>{host.name}</strong>
              <code>{host.directory}</code>
            </div>
          ))}
        </div>
        <div className="mt-4">
          <Alert variant="info" title={d.uiTitle}>
            {d.uiBody}
          </Alert>
        </div>
      </Section>

      <Section className="section-alt">
        <SectionHead title={d.reqTitle} />
        <CheckList items={d.requirements} />
      </Section>

      <Section>
        <Alert variant="info" title={d.upgradeTitle}>
          {d.upgradeBody}
        </Alert>
        <div className="upgrade-row">
          <Badge variant="primary" pill>
            legalskills-lite
          </Badge>
          <span aria-hidden="true">→</span>
          <Badge variant="secondary" pill>
            legalskills
          </Badge>
        </div>
      </Section>
    </>
  );
}
