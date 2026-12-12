#!/usr/bin/env node
// Hook PreToolUse de Claude Code : refuse certaines commandes Bash / PowerShell
// avant leur exécution. Les règles actives sont passées en arguments, ce qui permet
// d'activer des règles globales (settings utilisateur) et d'autres propres à un projet.
//
// Usage : node guard-commands.js <regle> [<regle>...]
// Code de sortie 2 = commande bloquée, le motif (stderr) est renvoyé à Claude.

'use strict';

// ---
// Règles disponibles

/** @type {Record<string, {test: (cmd: string) => boolean, reason: string}>} */
const RULES = {
  // Interdit à vie : aucune attribution IA dans l'historique git ni dans les PR.
  'no-ai-attribution': {
    test: (cmd) =>
      /\bgit\b[\s\S]*\bcommit\b|\bgh\s+pr\b/i.test(cmd) &&
      /co-authored-by|generated with \[?claude|noreply@anthropic\.com/i.test(cmd),
    reason:
      "Attribution IA interdite : retirer tout trailer Co-Authored-By et toute mention " +
      "'Generated with Claude Code' du message de commit ou de la PR.",
  },
  // Pas d'ancrage en début de ligne : rtk réécrit les commandes en « rtk git push ».
  'no-push': {
    // Options globales tolérées entre « git » et « push » (-C <chemin>, -c <clé=valeur>,
    // --option[=valeur]) ; on n'autorise rien d'autre pour ne pas bloquer un
    // « git commit -m "fix: push notifications" ».
    test: (cmd) =>
      /\bgit(?:\s+(?:-[Cc]\s+(?:"[^"]*"|'[^']*'|\S+)|--?[\w-]+(?:=\S+)?))*\s+push\b/i.test(cmd),
    reason:
      "git push interdit sur ce projet : je commite, l'utilisatrice pousse elle-même.",
  },
  // sed -i convertit les fins de ligne CRLF en LF sous Git Bash.
  'no-sed-inplace': {
    // sed doit être la commande lancée : en début de segment (début, |, ;, &, (, $( ,
    // saut de ligne, -exec de find), éventuellement derrière rtk/sudo/env/xargs.
    // Sinon un simple texte « sed -i » dans une chaîne (message, remplacement perl)
    // serait bloqué à tort.
    test: (cmd) =>
      /(?:^|[|;&(\n]|\$\(|\s-exec\s)\s*(?:(?:rtk|sudo|env|command|xargs(?:\s+-\S+)*)\s+)*sed\s[^|;&\n]*?(?<=\s)(?:-[a-zA-Z]*i|--in-place)\b/.test(cmd),
    reason:
      "sed -i interdit : il convertit CRLF en LF. Utiliser l'outil Edit ou perl -pi -e.",
  },
};

// ---
// Lecture de l'entrée du hook (JSON sur stdin)

/**
 * Lit stdin en entier.
 * @returns {Promise<string>} contenu brut
 */
function readStdin() {
  return new Promise((resolve, reject) => {
    let data = '';
    process.stdin.setEncoding('utf8');
    process.stdin.on('data', (chunk) => (data += chunk));
    process.stdin.on('end', () => resolve(data));
    process.stdin.on('error', reject);
  });
}

/**
 * Renvoie la première règle enfreinte par la commande, ou null.
 * @param {string} command commande shell à vérifier
 * @param {string[]} ruleNames règles actives
 * @returns {{name: string, reason: string} | null}
 */
function findViolation(command, ruleNames) {
  for (const name of ruleNames) {
    const rule = RULES[name];
    if (rule && rule.test(command)) return { name, reason: rule.reason };
  }
  return null;
}

async function main() {
  const ruleNames = process.argv.slice(2);
  const unknown = ruleNames.filter((n) => !RULES[n]);
  if (unknown.length > 0) {
    // Une faute de frappe dans settings.json ne doit pas désactiver la garde en silence.
    console.error(`guard-commands : règle(s) inconnue(s) : ${unknown.join(', ')}`);
    process.exit(2);
  }

  let input;
  try {
    input = JSON.parse(await readStdin());
  } catch (err) {
    // Entrée illisible : on laisse passer plutôt que bloquer tout le shell, mais on le signale.
    console.error(`guard-commands : entrée JSON illisible (${err.message}), commande non vérifiée`);
    process.exit(0);
  }

  const command = String(input?.tool_input?.command ?? '');
  const violation = findViolation(command, ruleNames);
  if (violation) {
    console.error(`Bloqué par le hook [${violation.name}] : ${violation.reason}`);
    process.exit(2);
  }
  process.exit(0);
}

if (require.main === module) {
  main();
}

module.exports = { RULES, findViolation };
