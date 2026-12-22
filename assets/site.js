'use strict';

// The examples are fixed illustrations. The site never accepts text for scanning.
const samples = [
  {
    label: 'Claude Code · Prompt · Privacy', tool: 'Claude Code', slug: 'claude-code',
    before: 'Send a summary to ', value: 'sam@example.org', stamp: 'Block',
    outcome: 'No prompt sent to the model.',
    why: 'Privacy blocks a recognised email address before this prompt leaves Claude Code.',
  },
  {
    label: 'VS Code · Checked draft · Privacy', tool: 'VS Code', slug: 'vscode',
    before: 'Send a summary to ', value: 'sam@example.org', stamp: 'Mask',
    outcome: 'Send a summary to [PII]',
    why: 'Review the masked draft before copying it. Your original file stays unchanged.',
  },
  {
    label: 'GitHub Copilot CLI · Prompt', tool: 'Copilot CLI', slug: 'copilot',
    before: 'Send a summary to ', value: 'sam@example.org', stamp: 'Gap',
    outcome: 'This prompt can reach the model.',
    why: 'Copilot CLI can check selected tool calls. Its prompt hook cannot stop this message.',
  },
];

function choice(selector, change) {
  const group = document.querySelector(selector);
  if (!group) return;
  const buttons = group.querySelectorAll('button');
  for (const button of buttons) {
    button.addEventListener('click', () => {
      for (const item of buttons) item.setAttribute('aria-pressed', String(item === button));
      change(button.dataset);
    });
  }
  group.hidden = false;
}

choice('.choices', ({ demo }) => {
  const sample = samples[Number(demo)];
  const field = document.querySelector('.payload');
  const mark = document.createElement('mark');
  mark.textContent = sample.value;
  field.replaceChildren(sample.before, mark);
  document.querySelector('.file-label').textContent = sample.label;
  const stamp = document.querySelector('.stamp');
  stamp.textContent = sample.stamp;
  stamp.className = 'stamp ' + sample.stamp.toLowerCase();
  document.querySelector('.verdict p').textContent = sample.outcome;
  document.querySelector('.result').textContent = sample.why;
  const guide = document.getElementById('sample-guide');
  guide.href = 'integrations/' + sample.slug + '.html';
  guide.textContent = 'Read the ' + sample.tool + ' guide →';
  document.getElementById('step').textContent = '0' + (Number(demo) + 1) + ' / 03';
});

choice('#integrations .filters', ({ filter }) => {
  let count = 0;
  for (const row of document.querySelectorAll('[data-coverage]')) {
    row.hidden = filter !== 'all' && row.dataset.coverage !== filter;
    if (!row.hidden) count++;
  }
  document.getElementById('match-count').textContent = count === 1 ? '1 tool shown' : count + ' tools shown';
});

choice('#install .filters', ({ platform }) => {
  for (const panel of document.querySelectorAll('[data-commands]')) {
    panel.hidden = panel.dataset.commands !== platform;
  }
});
document.querySelector('#install button[aria-pressed="true"]')?.click();

for (const element of document.querySelectorAll('.code')) {
  const copy = document.createElement('button');
  copy.className = 'copy';
  copy.type = 'button';
  copy.textContent = 'Copy';
  copy.setAttribute('aria-live', 'polite');
  let timer;
  copy.addEventListener('click', async () => {
    const code = element.querySelector('code');
    try {
      await navigator.clipboard.writeText(code.textContent);
      copy.textContent = 'Copied';
    } catch {
      const range = document.createRange();
      range.selectNodeContents(code);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      copy.textContent = 'Selected';
    }
    clearTimeout(timer);
    timer = setTimeout(() => { copy.textContent = 'Copy'; }, 2200);
  });
  element.append(copy);
}

// Only a deliberate click opens the public draft. No background requests or storage.
const pilot = document.querySelector('#pilot');
if (pilot) {
  const preview = document.getElementById('draft');
  const link = document.getElementById('interest');
  function prepare() {
    const { tool, os, goal, role } = pilot.elements;
    const title = 'Preview interest — ' + tool.value + ' on ' + os.value;
    const body = [
      'I would like to test GuardTrellis when the beta opens.',
      '', 'Tool — ' + tool.value, 'Operating system — ' + os.value,
      'Use — ' + role.value, 'First workflow — ' + goal.value,
      '', 'Please reply on this issue if a suitable trial becomes available.',
    ].join('\n');
    preview.textContent = body;
    link.href = 'https://github.com/guardtrellis/guardtrellis/issues/new?' + new URLSearchParams({ title, body });
  }
  pilot.addEventListener('change', prepare);
  pilot.addEventListener('submit', event => event.preventDefault());
  prepare();
  pilot.hidden = false;
}
