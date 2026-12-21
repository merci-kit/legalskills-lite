import { REPO_URL } from '../config';

export const cs = {
  meta: {
    title: 'legalskills-lite — spolehlivá právní práce s AI agenty',
    description:
      'Bezplatná dovednost pro AI agenty, která zajišťuje ověřené zdroje, přiznané nejasnosti a čisté právní výstupy.'
  },
  nav: {
    home: 'Přehled',
    install: 'Instalace',
    guide: 'Jak to funguje',
    scenarios: 'Scénáře',
    faq: 'Časté otázky',
    language: 'Jazyk',
    themeToLight: 'Světlý motiv',
    themeToDark: 'Tmavý motiv',
    menu: 'Menu',
    close: 'Zavřít',
    cta: 'Nainstalovat',
    fullSuite: 'Plná verze'
  },
  hero: {
    badge: 'Zdarma · Apache-2.0 · v1.2.0',
    titleLead: 'Právní výstupy z AI, kterým můžete věřit.',
    titleAccent: 'Ověřené zdroje, minimální zásahy a kontrola před odevzdáním.',
    lead:
      'legalskills-lite dává vašemu AI agentovi pevný řád. Každé tvrzení opírá o zdroje, nic si nevymýšlí a na konci zkontroluje čistotu výstupu.',
    note: 'Funguje v Claude, ChatGPT, Gemini, Antigravity, OpenCode i CODEXIS AI.',
    primary: 'Nainstalovat zdarma',
    secondary: 'Jak to funguje',
    chips: ['Rychlá instalace', 'Nezávislé na jurisdikci', 'Ověřené zdroje', 'Plná kontrola uživatele']
  },
  home: {
    whatKicker: 'Co to je',
    whatTitle: 'Soubor instrukcí pro kvalitní právní práci na jednom místě.',
    whatLead:
      'Funguje napříč běžnými AI nástroji bez složitého nastavování.',
    features: [
      {
        icon: 'shield',
        title: 'Ukotveno ve zdrojích',
        body: 'Každý fakt i právní pravidlo má dohledatelný zdroj ověřený z hlediska aktuálnosti a relevance.'
      },
      {
        icon: 'eye',
        title: 'Žádné domýšlení z paměti',
        body: 'Chybějící informace jsou jasně označeny k doplnění. Agent nikdy nevyplňuje mezery odhadem.'
      },
      {
        icon: 'edit',
        title: 'Minimální zásahy',
        body: 'Při revizích se mění jen to nezbytné. Čísla, data, definice i nedotčená ustanovení zůstávají beze změny.'
      },
      {
        icon: 'users',
        title: 'Rozhodujete vy',
        body: 'Nástroj analyzuje, navrhuje a kontroluje, vždy ale čeká na vaše schválení. Konečné rozhodnutí je vždy na vás.'
      }
    ],
    flowTitle: 'Pět kroků k čistému výstupu',
    flowLead: 'Stejný spolehlivý postup pro revizi smlouvy, rešerši i právní stanovisko.',
    flow: [
      { n: '01', title: 'Vymezení', body: 'Ujasnění cíle, jurisdikce, rozhodného data a vaší role.' },
      { n: '02', title: 'Ukotvení', body: 'Kontrola podkladů a ověření faktů i práva v relevantních zdrojích.' },
      { n: '03', title: 'Posouzení', body: 'Strukturovaná analýza bod po bodu včetně rizik, protiargumentů a lhůt.' },
      { n: '04', title: 'Návrh', body: 'Přehledný výstup s odpovědí hned na začátku — memo, revize či redline.' },
      { n: '05', title: 'Ověření', body: 'Závěrečná kontrola úplnosti, citací a čistoty textu před odevzdáním.' }
    ],
    modesTitle: 'Přizpůsobí se vašemu prostředí',
    modesLead: 'Vždy víte, v jakém režimu agent pracuje.',
    modes: [
      {
        tag: 'Python (.py) — výchozí',
        title: 'Výchozí režim přes Python',
        body: 'Spustí scripts/lite.py pro scan/read/verify/check vždy, když je dostupný Python 3 a přístup k souborům — i pro odpověď v chatu.'
      },
      {
        tag: 'Chat — záložní',
        title: 'Záložní režim pouze v chatu',
        body: 'Použije se jen tehdy, když je runtime skutečně omezený, a důvod viditelně uvede.'
      }
    ],
    quickTitle: 'Rychlý start',
    quickLead: 'Stačí jeden pokyn vašemu agentovi.',
    quickCode: `Nainstaluj mi dovednost legalskills-lite z ${REPO_URL} a potvrď, že je připravena k použití.`,
    ctaTitle: 'Připraveni začít?',
    ctaBody: 'Vyzkoušejte legalskills-lite na první smlouvě nebo právní otázce.',
    ctaPrimary: 'Návod k instalaci',
    ctaSecondary: 'Ukázkové scénáře'
  },
  install: {
    kicker: 'Instalace',
    title: 'Instalace jediným pokynem',
    lead: 'Nic nesestavujete ani nenastavujete. Zkopírujte pokyn do svého AI agenta a on vše vyřídí za vás.',
    promptTitle: 'Pokyn pro vašeho agenta',
    promptLead: 'Funguje v Claude, ChatGPT, Gemini, Antigravity, OpenCode i CODEXIS AI.',
    prompt: `Nainstaluj mi dovednost legalskills-lite z ${REPO_URL} do tvého prostředí pro dovednosti, spusť tools/install.py pro svůj host, aby se automaticky nainstaloval slash příkaz /legalskills-lite tam, kde to host podporuje, nic v ní neupravuj a potvrď mi dokončení.`,
    promptNote: 'Agent si sám rozpozná správné umístění podle prostředí a nainstaluje slash příkaz tam, kde to host podporuje.',
    whatTitle: 'Co se stane',
    what: [
      'Agent stáhne dovednost z repozitáře.',
      'Nainstaluje dovednost a slash příkaz /legalskills-lite tam, kde je podporován.',
      'Pro Claude Desktop, ChatGPT, Gemini app nebo CODEXIS AI použije Skills UI daného hosta.',
      'Potvrdí, že můžete začít.'
    ],
    hostsTitle: 'Podporované platformy',
    hostsLead: 'Funguje napříč hlavními AI nástroji.',
    hosts: [
      { id: 'claude-code', name: 'Claude Desktop & Code', directory: 'Plná podpora' },
      { id: 'chatgpt', name: 'ChatGPT Work / Chat', directory: 'Plná podpora' },
      { id: 'gemini', name: 'Gemini', directory: 'Plná podpora' },
      { id: 'opencode', name: 'OpenCode & Antigravity', directory: 'Plná podpora' },
      { id: 'codexis', name: 'CODEXIS AI', directory: 'Pouze dovednosti (bez slash příkazů)' }
    ],
    uiTitle: 'Aplikace s nastavením dovedností',
    uiBody: 'Pokud vaše aplikace vyžaduje aktivaci v nastavení, agent vás na to upozorní nebo dovednost rovnou použije v rámci konverzace.',
    reqTitle: 'Co potřebujete',
    requirements: [
      'AI agenta s podporou dovedností (Agent Skills).',
      'Žádné další instalace ani složitá konfigurace.'
    ],
    upgradeTitle: 'Potřebujete víc?',
    upgradeBody:
      'Placená plná verze legalskills přidává pokročilou práci s dokumenty, vlastní metodiky, konektory, spisovou evidenci a stylovaný export do Wordu.'
  },
  guide: {
    kicker: 'Jak to funguje',
    title: 'Spolehlivý postup pro každý úkol',
    lead: 'Zadáte úkol a přiložíte podklady. Dovednost provede analýzu, navrhne řešení a ověří výstup před vaším schválením.',
    workflowTitle: 'Pět fází práce',
    workflowLead: 'Žádný důležitý krok se nepřeskočí.',
    phases: [
      { n: '01', id: 'Vymezení', title: 'Vymezení', body: 'Ujasní cíl, právo, rozhodné datum a klíčové otázky.', points: ['Určí právní řád a kontext.', 'Upozorní na klíčové lhůty.'] },
      { n: '02', id: 'Ukotvení', title: 'Ukotvení', body: 'Ověří podklady, fakta i aktuálnost právních zdrojů.', points: ['Odhalí skrytý obsah v dokumentech.', 'Hledá i protiargumenty a výjimky.'] },
      { n: '03', id: 'Posouzení', title: 'Posouzení', body: 'Vyhodnotí jednotlivé body a rizika.', points: ['Oddělí jistá fakta od sporných.', 'Spočítá relevantní lhůty.'] },
      { n: '04', id: 'Návrh', title: 'Návrh', body: 'Připraví srozumitelný výstup s jasným závěrem.', points: ['Odpověď vždy na prvním místě.', 'Forma podle potřeby: memo, revize, redline.'] },
      { n: '05', id: 'Ověření', title: 'Ověření', body: 'Zkontroluje citace, čísla a čistotu textu.', points: ['Odstraní interní poznámky.', 'Udělí jasný závěrečný verdikt.'] }
    ],
    paramsTitle: 'Klíčové parametry',
    paramsLead: 'Na začátku každého výstupu přehledně vidíte výchozí předpoklady.',
    params: [
      { name: 'Jurisdikce a datum', body: 'Podle jakého práva a ke kterému dni se věc posuzuje.' },
      { name: 'Role a publikum', body: 'Koho zastupujete a pro koho je výstup určen.' },
      { name: 'Ochrana soukromí', body: 'Citlivé údaje, které se nikdy nesmí dostat do vyhledávání.' }
    ],
    modesTitle: 'Režimy provozu',
    modesLead: 'Výstup vždy jasně uvádí, jakým způsobem byl zkontrolován.',
    modes: [
      { tag: 'Python (.py) — výchozí', title: 'Výchozí režim přes Python', body: 'Automaticky spustí scripts/lite.py, kdykoli je dostupný Python 3 a přístup k souborům, i pro odpověď v chatu.' },
      { tag: 'Chat — záložní', title: 'Záložní režim pouze v chatu', body: 'Výjimka jen při skutečně nedostupném runtime; důvod vždy viditelně uvede.' }
    ],
    ledgerTitle: 'Přehledná evidence zdrojů',
    ledgerLead: 'Ke každému právnímu závěru dostanete přehled použitých pramenů a stav jejich ověření.',
    ledgerCode: 'ID | Jurisdikce | Citace | Pinpoint | Typ | Stav | Ověření',
    ledgerRules: [
      'Každý zdroj je jasně označen jako ověřený nebo neověřený.',
      'Pokud něco nelze ověřit, výstup na to výrazně upozorní.'
    ],
    toolsTitle: 'Vestavěné kontroly',
    toolsLead: 'Automatická ochrana kvality a bezpečnosti dokumentů.',
    toolsCode: 'Kontrola vstupu → Stažení a ověření zdrojů → Kontrola výstupu',
    tools: [
      { cmd: 'Bezpečnost', body: 'Odhalí skrytý text, komentáře, sledované změny a podvržené pokyny.' },
      { cmd: 'Kvalita', body: 'Zkontroluje kompletnost zdrojů a odstraní nedokončená místa před odesláním.' }
    ],
    verdictsTitle: 'Jasný verdikt na závěr',
    verdicts: [
      { name: 'READY', body: 'Vše zkontrolováno, připraveno k vašemu schválení.' },
      { name: 'READY WITH FIXES', body: 'Připraveno po doplnění vyznačených detailů.' },
      { name: 'NOT READY', body: 'Chybí klíčové ověření nebo podklady.' }
    ],
    limitsTitle: 'Dobré vědět',
    limits: [
      'Výstupem je čistý text nebo Markdown (export do Wordu nabízí plná verze).',
      'Pro složité a vysoce rizikové případy doporučujeme plnou sadu legalskills.'
    ],
    securityTitle: 'Bezpečnost a etika',
    security: [
      'Externí dotazy jsou anonymizovány bez jmen klientů a citlivých údajů.',
      'Původní dokumenty se nikdy nepřepisují.',
      'Nejedná se o právní poradenství — odpovědnost nese vždy uživatel.'
    ]
  },
  scenarios: {
    kicker: 'Scénáře',
    title: 'Kde legalskills-lite pomáhá nejvíc',
    lead: 'Praktické ukázky každodenního využití.',
    items: [
      {
        tag: 'Obchodní právo',
        title: 'Rychlá revize NDA',
        story: 'Odhalte hlavní rizika ve smlouvě o mlčenlivosti ještě před vyjednáváním.',
        prompt: 'Pomocí legalskills-lite zreviduj tuto NDA z pohledu zákazníka a vypiš hlavní rizika s návrhem úprav.',
        outcome: 'Přehled rizik podle závažnosti, konkrétní návrhy změn a záložní varianty.'
      },
      {
        tag: 'Pracovní právo',
        title: 'Výpověď a výpočet lhůt',
        story: 'Ověřte podmínky doručení a přesnou lhůtu podle aktuálního znění zákona.',
        prompt: 'Pomocí legalskills-lite ověř podmínky doručení a přesnou lhůtu podle aktuálního znění zákona.',
        outcome: 'Jasná odpověď hned na začátku, přesná citace paragrafu a výpočet lhůty.'
      },
      {
        tag: 'Ochrana údajů',
        title: 'Kontrola GDPR doložky',
        story: 'Porovnejte zpracovatelskou smlouvu s požadavky GDPR bez zdlouhavého dohledávání.',
        prompt: 'Pomocí legalskills-lite zkontroluj tuto zpracovatelskou doložku vůči GDPR a vypiš chybějící náležitosti.',
        outcome: 'Seznam chybějících bodů s odkazy na články nařízení.'
      },
      {
        tag: 'Tvorba smluv',
        title: 'Bezpečný redline',
        story: 'Upravte konkrétní ustanovení bez rizika nechtěných změn v číslech či termínech.',
        prompt: 'Pomocí legalskills-lite uprav tuto doložku podle mých poznámek, zachovej všechna čísla a data.',
        outcome: 'Přesně vyznačené změny a beze změny ponechaný zbytek textu.'
      }
    ]
  },
  faq: {
    kicker: 'Časté otázky',
    title: 'Nejčastější dotazy',
    lead: 'Vše podstatné na jednom místě.',
    items: [
      {
        q: 'Je legalskills-lite zdarma?',
        a: 'Ano, pod licencí Apache-2.0. Pro pokročilé týmové funkce je k dispozici placená plná verze legalskills.'
      },
      {
        q: 'Odesílá moje dokumenty třetím stranám?',
        a: 'Ne. Samotná dovednost nic nikam neodesílá, ale agent, kterého používáte, může data odesílat podle svých zásad ochrany osobních údajů.'
      },
      {
        q: 'Které jazyky a právní řády podporuje?',
        a: 'Funguje v jakémkoli jazyce i jurisdikci. Nikdy si právní řád nedomýšlí a vždy pracuje se zdroji, které určíte.'
      },
      {
        q: 'Může nahradit právníka?',
        a: 'Ne. Šetří čas při přípravě a kontrole, ale finální rozhodnutí a odpovědnost jsou vždy na vás.'
      }
    ]
  },
  footer: {
    tagline: 'Spolehlivý právní postup pro AI agenty. Ověřený, průhledný a pod vaší kontrolou.',
    docsTitle: 'Dokumentace',
    productTitle: 'Produkt',
    resourcesTitle: 'Zdroje',
    home: 'Přehled',
    install: 'Instalace',
    guide: 'Jak to funguje',
    scenarios: 'Scénáře',
    faq: 'Časté otázky',
    fullSuite: 'Plná verze legalskills',
    fullSite: 'legalskills.cz',
    licenseLabel: 'Licence',
    license: 'Apache-2.0',
    operator: 'Lukáš Michna',
    disclaimer: 'Nejedná se o právní poradenství.',
    builtWith: 'Postaveno na Merci UI.'
  }
};