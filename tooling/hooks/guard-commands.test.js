// Tests du hook guard-commands — lancer avec : node --test guard-commands.test.js
'use strict';

const { test } = require('node:test');
const assert = require('node:assert/strict');
const { spawnSync } = require('node:child_process');
const path = require('node:path');
const { findViolation } = require('./guard-commands.js');

const ALL = ['no-ai-attribution', 'no-push', 'no-sed-inplace'];

// ---
// Cas bloqués

const blocked = [
  ['no-push', 'git push'],
  ['no-push', 'git push origin feat/x'],
  ['no-push', 'rtk git push'],
  ['no-push', 'git -C "C:/repo" push'],
  ['no-push', 'git add . && git push -u origin main'],
  ['no-sed-inplace', "sed -i 's/a/b/' fichier.dart"],
  ['no-sed-inplace', "sed -E -i 's/a/b/' f"],
  ['no-sed-inplace', "sed -Ei 's/a/b/' f"],
  ['no-sed-inplace', "sed --in-place 's/a/b/' f"],
  ['no-sed-inplace', "rtk sed -i 's/a/b/' f"],
  ['no-sed-inplace', "cd lib && sed -i 's/a/b/' f.dart"],
  ['no-sed-inplace', "grep -l x lib | xargs sed -i 's/a/b/'"],
  ['no-sed-inplace', "find lib -name '*.dart' -exec sed -i 's/a/b/' {} +"],
  ['no-ai-attribution', 'git commit -m "feat: x\n\nCo-Authored-By: Claude <noreply@anthropic.com>"'],
  ['no-ai-attribution', "git commit -m @'\nfix: y\n\nco-authored-by: Claude Opus\n'@"],
  ['no-ai-attribution', 'gh pr create --body "Résumé\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)"'],
];

for (const [rule, cmd] of blocked) {
  test(`doit bloquer via ${rule} : ${cmd.split('\n')[0]}`, () => {
    // Arrange / Act
    const result = findViolation(cmd, ALL);
    // Assert
    assert.equal(result?.name, rule);
  });
}

// ---
// Cas autorisés

const allowed = [
  'git status',
  'git commit -m "feat(store): ajout pack de pièces"',
  'git log --oneline -5',
  'git commit -m "fix(notifications): push quotidien corrigé"',
  'git log --grep push',
  'rtk git diff',
  "sed -n '1,20p' fichier.dart",
  "sed 's/a/b/' entree.txt > sortie.txt",
  "grep -i pushNotification lib -r | sed 's/x/y/'",
  // Faux positif rencontré : « sed -i » cité dans du texte, pas lancé
  "perl -pi -e 's/a/pas de sed -i, fins de ligne/' memo.md",
  'git commit -m "docs(regles): interdire sed -i sous Windows"',
  'flutter test --reporter failures-only',
  'gh pr view 12',
];

for (const cmd of allowed) {
  test(`doit autoriser : ${cmd}`, () => {
    // Arrange / Act
    const result = findViolation(cmd, ALL);
    // Assert
    assert.equal(result, null);
  });
}

// ---
// Portée des règles et comportement du processus

test('doit autoriser git push si la règle no-push est inactive', () => {
  // Arrange
  const rules = ['no-ai-attribution'];
  // Act
  const result = findViolation('git push', rules);
  // Assert
  assert.equal(result, null);
});

/**
 * Lance le hook comme Claude Code le fait (JSON sur stdin).
 * @param {string[]} args règles
 * @param {string} stdin entrée brute
 * @returns {import('node:child_process').SpawnSyncReturns<string>}
 */
function runHook(args, stdin) {
  return spawnSync(process.execPath, [path.join(__dirname, 'guard-commands.js'), ...args], {
    input: stdin,
    encoding: 'utf8',
  });
}

test('doit sortir en code 2 avec le motif sur stderr quand la commande est bloquée', () => {
  // Arrange
  const stdin = JSON.stringify({ tool_name: 'Bash', tool_input: { command: 'git push' } });
  // Act
  const res = runHook(['no-push'], stdin);
  // Assert
  assert.equal(res.status, 2);
  assert.match(res.stderr, /no-push/);
});

test('doit sortir en code 0 pour une commande autorisée venant de PowerShell', () => {
  // Arrange
  const stdin = JSON.stringify({ tool_name: 'PowerShell', tool_input: { command: 'git status' } });
  // Act
  const res = runHook(['no-push'], stdin);
  // Assert
  assert.equal(res.status, 0);
});

test('doit bloquer si une règle inconnue est configurée', () => {
  // Arrange
  const stdin = JSON.stringify({ tool_input: { command: 'ls' } });
  // Act
  const res = runHook(['no-pusj'], stdin);
  // Assert
  assert.equal(res.status, 2);
  assert.match(res.stderr, /inconnue/);
});
