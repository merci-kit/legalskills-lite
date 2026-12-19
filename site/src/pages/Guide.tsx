import { Badge, Card, CardContent, CardDescription, CardHeader, CardTitle, Typography } from 'merci-ui';
import { content, type Lang } from '../content';
import { CheckList, CopyBlock, PageHero, Section, SectionHead } from '../components/ui';

export function GuidePage({ lang }: { lang: Lang }) {
  const t = content[lang];
  const d = t.guide;

  return (
    <>
      <PageHero kicker={d.kicker} title={d.title} lead={d.lead} />

      <Section>
        <SectionHead title={d.workflowTitle} lead={d.workflowLead} />
        <div className="phase-list">
          {d.phases.map((phase) => (
            <Card key={phase.n} className="phase-card">
              <CardHeader>
                <span className="phase-n">{phase.n}</span>
                <div>
                  <Badge variant="primary" pill>
                    {phase.id}
                  </Badge>
                  <CardTitle as="h3">{phase.title}</CardTitle>
                  <CardDescription>{phase.body}</CardDescription>
                </div>
              </CardHeader>
              <CardContent>
                <CheckList items={phase.points} />
              </CardContent>
            </Card>
          ))}
        </div>
      </Section>

      <Section className="section-alt">
        <SectionHead title={d.paramsTitle} lead={d.paramsLead} />
        <div className="param-grid">
          {d.params.map((param) => (
            <div key={param.name} className="param-row">
              <code>{param.name}</code>
              <span>{param.body}</span>
            </div>
          ))}
        </div>
      </Section>

      <Section>
        <SectionHead title={d.modesTitle} lead={d.modesLead} />
        <div className="grid grid-2">
          {d.modes.map((mode) => (
            <Card key={mode.tag}>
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

      <Section className="section-alt">
        <SectionHead title={d.ledgerTitle} lead={d.ledgerLead} />
        <CopyBlock label={d.ledgerTitle} text={d.ledgerCode} />
        <CheckList className="mt-4" items={d.ledgerRules} />
      </Section>

      <Section>
        <SectionHead title={d.toolsTitle} lead={d.toolsLead} />
        <CopyBlock label={d.toolsTitle} text={d.toolsCode} />
        <div className="tool-list">
          {d.tools.map((tool) => (
            <div key={tool.cmd} className="tool-row">
              <code>{tool.cmd}</code>
              <Typography variant="body" tone="secondary">
                {tool.body}
              </Typography>
            </div>
          ))}
        </div>
      </Section>

      <Section className="section-alt">
        <SectionHead title={d.verdictsTitle} />
        <div className="grid grid-3">
          {d.verdicts.map((verdict) => (
            <Card key={verdict.name}>
              <CardHeader>
                <CardTitle as="h3">
                  <code>{verdict.name}</code>
                </CardTitle>
                <CardDescription>{verdict.body}</CardDescription>
              </CardHeader>
            </Card>
          ))}
        </div>
      </Section>

      <Section>
        <div className="grid grid-2">
          <div>
            <SectionHead title={d.limitsTitle} />
            <CheckList variant="x" items={d.limits} />
          </div>
          <div>
            <SectionHead title={d.securityTitle} />
            <CheckList items={d.security} />
          </div>
        </div>
      </Section>
    </>
  );
}
