import { Accordion, AccordionContent, AccordionItem, AccordionTrigger, Typography } from 'merci-ui';
import { content, type Lang } from '../content';
import { PageHero, Section } from '../components/ui';

export function FaqPage({ lang }: { lang: Lang }) {
  const t = content[lang];
  const d = t.faq;

  return (
    <>
      <PageHero kicker={d.kicker} title={d.title} lead={d.lead} />
      <Section narrow>
        <Accordion type="single" collapsible defaultValue="faq-0">
          {d.items.map((item, index) => (
            <AccordionItem key={item.q} value={`faq-${index}`}>
              <AccordionTrigger>{item.q}</AccordionTrigger>
              <AccordionContent>
                <Typography variant="body" tone="secondary">
                  {item.a}
                </Typography>
              </AccordionContent>
            </AccordionItem>
          ))}
        </Accordion>
      </Section>
    </>
  );
}
