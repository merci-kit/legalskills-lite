import { Badge, Card, CardContent, CardDescription, CardHeader, CardTitle, Typography } from 'merci-ui';
import { content, type Lang } from '../content';
import { BrandText, CopyBlock, PageHero, Section } from '../components/ui';

export function ScenariosPage({ lang }: { lang: Lang }) {
  const t = content[lang];
  const d = t.scenarios;

  return (
    <>
      <PageHero kicker={d.kicker} title={<BrandText text={d.title} />} lead={d.lead} />
      <Section>
        <div className="scenario-list">
          {d.items.map((item) => (
            <Card key={item.title} className="scenario-card">
              <CardHeader>
                <Badge variant="primary" pill>
                  {item.tag}
                </Badge>
                <CardTitle as="h3">{item.title}</CardTitle>
                <CardDescription>{item.story}</CardDescription>
              </CardHeader>
              <CardContent>
                <CopyBlock label={lang === 'cs' ? 'Zadání' : 'Prompt'} text={item.prompt} />
                <div className="outcome">
                  <Typography variant="caption" className="kicker">
                    {lang === 'cs' ? 'Jaký výstup můžete očekávat' : 'What output you can expect'}
                  </Typography>
                  <Typography variant="body" tone="secondary">
                    {item.outcome}
                  </Typography>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </Section>
    </>
  );
}
