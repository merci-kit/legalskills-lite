import { REPO_URL } from '../config';

export const en = {
  meta: {
    title: 'legalskills-lite — reliable legal work with AI agents',
    description:
      'A free AI agent skill that ensures verified sources, explicit uncertainties, and clean legal deliverables.'
  },
  nav: {
    home: 'Overview',
    install: 'Install',
    guide: 'How it works',
    scenarios: 'Scenarios',
    faq: 'FAQ',
    language: 'Language',
    themeToLight: 'Light theme',
    themeToDark: 'Dark theme',
    menu: 'Menu',
    close: 'Close',
    cta: 'Install',
    fullSuite: 'Full suite'
  },
  hero: {
    badge: 'Free · Apache-2.0 · v1.2.0',
    titleLead: 'AI legal work you can actually trust.',
    titleAccent: 'Verified sources, minimal edits, and a final quality check.',
    lead:
      'legalskills-lite gives your AI agent a disciplined legal workflow. Every claim is backed by sources, gaps are never invented, and every deliverable is checked before you see it.',
    note: 'Works in Claude, ChatGPT, Gemini, Antigravity, OpenCode, and CODEXIS AI.',
    primary: 'Install for free',
    secondary: 'How it works',
    chips: ['Quick setup', 'Jurisdiction-neutral', 'Verified sources', 'You stay in control']
  },
  home: {
    whatKicker: 'What it is',
    whatTitle: 'A set of instructions for quality legal work in one place.',
    whatLead:
      'Works across major AI tools with zero complicated setup.',
    features: [
      {
        icon: 'shield',
        title: 'Grounded in sources',
        body: 'Every fact and legal rule is linked to a source verified for currency and relevance.'
      },
      {
        icon: 'eye',
        title: 'No guessing from memory',
        body: 'Missing details are clearly flagged for your input. The agent never fills gaps by guessing.'
      },
      {
        icon: 'edit',
        title: 'Minimal edits',
        body: 'Revisions change only what is necessary. Numbers, dates, definitions, and untouched clauses stay intact.'
      },
      {
        icon: 'users',
        title: 'You decide',
        body: 'It analyzes, drafts, and checks, but always waits for your approval. The final decision is always yours.'
      }
    ],
    flowTitle: 'Five steps to a clean deliverable',
    flowLead: 'One reliable loop for contract reviews, research, memos, and redlines.',
    flow: [
      { n: '01', title: 'Frame', body: 'Clarify the goal, jurisdiction, reference date, and your role.' },
      { n: '02', title: 'Ground', body: 'Inspect inputs and verify facts and law against relevant sources.' },
      { n: '03', title: 'Assess', body: 'Analyze issue by issue, including risks, counterarguments, and deadlines.' },
      { n: '04', title: 'Draft', body: 'Deliver an answer-first output—memo, review, or redline.' },
      { n: '05', title: 'Verify', body: 'Final check for completeness, citations, and clean formatting.' }
    ],
    modesTitle: 'Adapts to your environment',
    modesLead: 'You always know how your output was verified.',
    modes: [
      {
        tag: 'Python (.py) — default',
        title: 'Python-backed mode by default',
        body: 'Runs scripts/lite.py for scan/read/verify/check whenever Python 3 and file access are available—even for chat replies.'
      },
      {
        tag: 'Chat — fallback',
        title: 'Chat-only fallback',
        body: 'Used only when the code runtime is genuinely restricted, with the reason stated visibly.'
      }
    ],
    quickTitle: 'Quick start',
    quickLead: 'One instruction to your agent is all it takes.',
    quickCode: `Install the legalskills-lite skill from ${REPO_URL} and confirm when it is ready to use.`,
    ctaTitle: 'Ready to start?',
    ctaBody: 'Try legalskills-lite on your next contract or legal question.',
    ctaPrimary: 'Installation guide',
    ctaSecondary: 'See scenarios'
  },
  install: {
    kicker: 'Installation',
    title: 'Install with one instruction',
    lead: 'Nothing to build or configure. Paste one prompt into your AI agent and it handles the rest.',
    promptTitle: 'Prompt for your agent',
    promptLead: 'Works in Claude, ChatGPT, Gemini, Antigravity, OpenCode, and CODEXIS AI.',
    prompt: `Install the legalskills-lite skill from ${REPO_URL} into your skills environment, run tools/install.py for your host to install the /legalskills-lite slash command automatically where supported, leave it unmodified, and confirm once ready.`,
    promptNote: 'Your agent automatically detects the right setup for its environment and installs the slash command where the host supports it.',
    whatTitle: 'What happens',
    what: [
      'The agent fetches the skill from the repository.',
      'Adds the skill and the /legalskills-lite slash command where supported.',
      'For Claude Desktop, ChatGPT, Gemini app, or CODEXIS AI, uses the host Skills UI.',
      'Confirms you are ready to go.'
    ],
    hostsTitle: 'Supported platforms',
    hostsLead: 'Works across leading AI workspaces.',
    hosts: [
      { id: 'claude-code', name: 'Claude Desktop & Code', directory: 'Full support' },
      { id: 'chatgpt', name: 'ChatGPT Work / Chat', directory: 'Full support' },
      { id: 'gemini', name: 'Gemini', directory: 'Full support' },
      { id: 'opencode', name: 'OpenCode & Antigravity', directory: 'Full support' },
      { id: 'codexis', name: 'CODEXIS AI', directory: 'Skills only (no slash commands)' }
    ],
    uiTitle: 'Apps with settings-based skills',
    uiBody: 'If your app manages skills through settings, your agent will let you know or apply the workflow directly in chat.',
    reqTitle: 'Requirements',
    requirements: [
      'Any AI agent supporting Agent Skills.',
      'No extra installations or complex setup.'
    ],
    upgradeTitle: 'Need more?',
    upgradeBody:
      'The paid full legalskills suite adds advanced document engineering, custom playbooks, connectors, matter dockets, and styled Word export.'
  },
  guide: {
    kicker: 'How it works',
    title: 'A reliable process for every matter',
    lead: 'Provide your task and documents. The skill analyzes, drafts, and verifies the result before you approve it.',
    workflowTitle: 'Five phases',
    workflowLead: 'No critical step is skipped.',
    phases: [
      { n: '01', id: 'Frame', title: 'Frame', body: 'Clarifies the goal, governing law, date, and key questions.', points: ['Pins jurisdiction and context.', 'Flags critical deadlines.'] },
      { n: '02', id: 'Ground', title: 'Ground', body: 'Checks inputs and verifies facts and legal sources.', points: ['Detects hidden content in documents.', 'Looks for counterarguments and exceptions.'] },
      { n: '03', id: 'Assess', title: 'Assess', body: 'Evaluates each issue and risk.', points: ['Separates settled facts from contested ones.', 'Computes relevant deadlines.'] },
      { n: '04', id: 'Draft', title: 'Draft', body: 'Produces a clear, answer-first deliverable.', points: ['Answer always comes first.', 'Adapts to memo, review, or redline.'] },
      { n: '05', id: 'Verify', title: 'Verify', body: 'Audits citations, figures, and final polish.', points: ['Strips out internal notes.', 'Gives a clear readiness verdict.'] }
    ],
    paramsTitle: 'Key parameters',
    paramsLead: 'Every output opens with its core assumptions clearly stated.',
    params: [
      { name: 'Jurisdiction & Date', body: 'Which law applies and as of what date.' },
      { name: 'Role & Audience', body: 'Who you represent and who will read the output.' },
      { name: 'Privacy', body: 'Sensitive names kept out of external searches.' }
    ],
    modesTitle: 'Operating modes',
    modesLead: 'The output always states how it was checked.',
    modes: [
      { tag: 'Python (.py) — default', title: 'Python-backed mode (default)', body: 'Runs scripts/lite.py automatically whenever Python 3 and file access are available, including chat replies.' },
      { tag: 'Chat — fallback', title: 'Chat-only fallback', body: 'Exception only when the runtime is genuinely unavailable; the reason is stated visibly.' }
    ],
    ledgerTitle: 'Clear source tracking',
    ledgerLead: 'Every legal conclusion comes with a clean overview of authorities and their verification status.',
    ledgerCode: 'ID | Jurisdiction | Citation | Pinpoint | Type | Status | Verification',
    ledgerRules: [
      'Every source is clearly marked as verified or unverified.',
      'Anything unverified is prominently flagged.'
    ],
    toolsTitle: 'Built-in safeguards',
    toolsLead: 'Automatic document safety and quality checks.',
    toolsCode: 'Inbound scan → Source fetch/verify → Outbound check',
    tools: [
      { cmd: 'Safety', body: 'Surfaces hidden text, comments, tracked changes, and embedded instructions.' },
      { cmd: 'Quality', body: 'Audits sources and catches unresolved blanks before anything is sent.' }
    ],
    verdictsTitle: 'Clear final verdicts',
    verdicts: [
      { name: 'READY', body: 'All checks passed—ready for your approval.' },
      { name: 'READY WITH FIXES', body: 'Ready once flagged items are filled in.' },
      { name: 'NOT READY', body: 'Missing key verification or facts.' }
    ],
    limitsTitle: 'Good to know',
    limits: [
      'Outputs are clean text or Markdown (styled Word export is in the full suite).',
      'For high-stakes matters, we recommend the full legalskills suite.'
    ],
    securityTitle: 'Security & ethics',
    security: [
      'External queries are anonymized—no client names or sensitive data.',
      'Original documents are never overwritten.',
      'Not legal advice—a qualified lawyer always remains responsible.'
    ]
  },
  scenarios: {
    kicker: 'Scenarios',
    title: 'Where legalskills-lite shines',
    lead: 'Everyday examples of what you can do.',
    items: [
      {
        tag: 'Commercial',
        title: 'Fast NDA review',
        story: 'Spot the biggest risks in an NDA before you start negotiating.',
        prompt: 'Using legalskills-lite, review this NDA from the customer’s side and list the top risks with proposed fixes.',
        outcome: 'Severity-ranked risks, concrete edits, and fallback options.'
      },
      {
        tag: 'Employment',
        title: 'Notice & deadlines',
        story: 'Check delivery rules and exact notice deadlines under current law.',
        prompt: 'Using legalskills-lite, check the delivery rules and exact notice deadline under current law.',
        outcome: 'Answer-first memo, exact statutory citation, and calculated deadline.'
      },
      {
        tag: 'Privacy',
        title: 'GDPR clause check',
        story: 'Compare a data-processing clause against GDPR requirements in minutes.',
        prompt: 'Using legalskills-lite, check this processing clause against GDPR and list any missing mandatory terms.',
        outcome: 'Clear gap list mapped to specific articles.'
      },
      {
        tag: 'Drafting',
        title: 'Safe redlining',
        story: 'Edit specific clauses without introducing silent changes to numbers or dates.',
        prompt: 'Using legalskills-lite, redline this clause per my notes while keeping all figures and dates intact.',
        outcome: 'Precise markup with all unaffected text untouched.'
      }
    ]
  },
  faq: {
    kicker: 'FAQ',
    title: 'Common questions',
    lead: 'Everything you need to know.',
    items: [
      {
        q: 'Is legalskills-lite free?',
        a: 'Yes, under the Apache-2.0 license. For advanced team workflows, the paid full legalskills suite is available.'
      },
      {
        q: 'Does it send my documents to third parties?',
        a: 'No. The skill itself sends nothing out, but the agent you use may send data according to its privacy notice.'
      },
      {
        q: 'Which languages and jurisdictions are supported?',
        a: 'Any language and any jurisdiction. It never assumes a default legal system and works with the sources you specify.'
      },
      {
        q: 'Can it replace a lawyer?',
        a: 'No. It accelerates preparation and review, while final decisions and responsibility stay with you.'
      }
    ]
  },
  footer: {
    tagline: 'A reliable legal workflow for AI agents. Verified, transparent, and under your control.',
    docsTitle: 'Documentation',
    productTitle: 'Product',
    resourcesTitle: 'Resources',
    home: 'Overview',
    install: 'Install',
    guide: 'How it works',
    scenarios: 'Scenarios',
    faq: 'FAQ',
    fullSuite: 'Full legalskills suite',
    fullSite: 'legalskills.cz',
    licenseLabel: 'License',
    license: 'Apache-2.0',
    operator: 'Lukáš Michna',
    disclaimer: 'Not legal advice.',
    builtWith: 'Built with Merci UI.'
  }
};