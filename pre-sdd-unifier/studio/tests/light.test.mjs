import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadEngine } from './helpers.mjs';
import { auditBlueprints, validateWithSchema } from './pyschema.mjs';
import { NOW, LATER, person, agent, ROLES, CONDITION, apply, approvedState, newProject, signOps, deepFreeze } from './states.mjs';

const E = loadEngine();
const studioDir = join(dirname(fileURLToPath(import.meta.url)), '..');
const CLI = join(studioDir, 'cli.mjs');
const VALIDATOR = join(studioDir, 'validate_handoff.py');
const SCHEMA = join(studioDir, 'schema', 'architecture-blueprint.schema.json');
const LIGHT = 'Light - unsigned';
const FULL_KEYS = ['g0', 'g1', 'g2', 'g3', 'label', 'authorized'];
const LIGHT_KEYS = [...FULL_KEYS, 'lightAuthorized', 'lightFacts'];
const label = (key) => E.SIGNOFF_ROLES.find((role) => role.key === key).label;
const gate = (state, now = NOW) => E.gateStatus(state, E.compute(state, { now }), { now });
const lightOn = (state) => apply(state, [{ op: 'set-run', light: true }]);
const lightOff = (state) => apply(state, [{ op: 'set-run', light: false }]);
const unsignedFull = () => approvedState({ roles: [] });
const unsignedLight = () => lightOn(unsignedFull());

test('gateStatus_lightG0G1G2Met_lightUnsignedAndNotAuthorized', () => {
  const state = unsignedLight();
  assert.equal(state.run.light, true);
  const got = gate(state);
  assert.deepEqual(Object.keys(got), LIGHT_KEYS);
  assert.deepEqual([got.g0.met, got.g1.met, got.g2.result, got.g3.status], [true, true, 'shortlist', 'Not signed']);
  assert.deepEqual([got.label, got.authorized, got.lightAuthorized, got.lightFacts], [LIGHT, false, true, []]);
  assert.deepEqual(got.g3.missingRoles, ROLES);
  assert.deepEqual(got.g3.problems, ROLES.map((key) => `${label(key)} has not signed.`));
});

test('gateStatus_lightFalse_sameStateReadsG2WithoutLightKey', () => {
  const full = gate(unsignedFull());
  assert.deepEqual(Object.keys(full), FULL_KEYS);
  assert.deepEqual([full.label, full.authorized], ['G2', false]);
  const { lightAuthorized, lightFacts, label: lightLabel, ...rest } = gate(unsignedLight());
  assert.deepEqual(lightFacts, []);
  assert.deepEqual([lightLabel, lightAuthorized], [LIGHT, true]);
  assert.deepEqual(rest, (({ label: x, ...r }) => r)(full), 'light changes only the label and adds the flag');
});

test('gateStatus_lightSignedByPerson_g3ApprovedAndAuthorized', () => {
  const state = lightOn(approvedState());
  const got = gate(state);
  assert.deepEqual(got, gate(approvedState()), 'signed by a person, a light run reads exactly as a full run');
  assert.deepEqual(Object.keys(got), FULL_KEYS);
  assert.deepEqual([got.g3.status, got.label, got.authorized], ['Approved', 'G3 Approved', true]);
  const conditional = gate(apply(apply(lightOn(approvedState({ roles: [] })), [CONDITION]), signOps(ROLES), person, LATER), LATER);
  assert.deepEqual([conditional.g3.status, conditional.label, conditional.authorized, Object.hasOwn(conditional, 'lightAuthorized')], ['Approved with conditions', 'G3 Approved with conditions', true, false]);
});

test('gateStatus_lightBeforeG2_keepsTheEarlierLabel', () => {
  const blank = gate(newProject({ light: true }));
  assert.deepEqual(blank, gate(newProject()));
  assert.deepEqual([blank.label, blank.authorized, Object.hasOwn(blank, 'lightAuthorized')], ['Draft', false, false]);
  const noOption = structuredClone(unsignedLight());
  noOption.options.list = [];
  const g1 = gate(noOption);
  assert.deepEqual([g1.g2.result, g1.label, Object.hasOwn(g1, 'lightAuthorized')], ['incomplete', 'G1', false]);
  const noOwners = apply(unsignedLight(), [{ op: 'set', entry: 'BUS-02.1', owner_name: '', due: '' }]);
  const g0 = gate(noOwners);
  assert.deepEqual([g0.g1.met, g0.label, g0.lightFacts], [true, LIGHT, ['BUS-02.1 is Open without an owner name and a due date (YYYY-MM-DD).']], 'a missing owner and due date is a fact only a person gives');
  const full = gate(lightOff(noOwners));
  assert.deepEqual([full.g1.met, full.label, Object.hasOwn(full, 'lightAuthorized')], [false, 'G0', false]);
});

test('gateStatus_lightQuickMode_discoveryAndNoLightAuthority', () => {
  const quick = apply(unsignedLight(), [{ op: 'set-run', mode: 'quick' }]);
  const got = gate(quick);
  assert.deepEqual([got.label, got.authorized, Object.hasOwn(got, 'lightAuthorized')], ['Discovery', false, false]);
});

test('gateStatus_lightRejectedRole_blockedAndNoLightAuthority', () => {
  const state = apply(unsignedLight(), [{ op: 'sign', role: 'data_owner', decision: 'Rejected' }]);
  const got = gate(state);
  assert.deepEqual([got.g3.status, got.label, got.authorized, Object.hasOwn(got, 'lightAuthorized')], ['Blocked', 'Blocked', false, false]);
});

test('gateStatus_lightChangeAfterSigning_lightUnsignedUntilSignedAgain', () => {
  const state = apply(lightOn(approvedState()), [{ op: 'set', entry: 'BUS-01.1', value: 'Cut refund handling time to two days' }], person, LATER);
  const got = gate(state, LATER);
  assert.deepEqual([got.g3.status, got.label, got.authorized, got.lightAuthorized], ['Review', LIGHT, false, true]);
});

test('gateStatus_lightRun_neverTicksOrSignsAnything', () => {
  const state = deepFreeze(unsignedLight());
  const before = JSON.stringify(state);
  E.compute(state, { now: NOW });
  E.handoffBlueprint(state, E.compute(state, { now: NOW }), { now: NOW });
  assert.equal(JSON.stringify(state), before);
  assert.deepEqual(state.gate.signoffs, []);
  assert.deepEqual(state.history.filter((c) => ['sign', 'check'].includes(c.op) && c.actor && c.actor.type !== 'person').map((c) => c.op), []);
});

test('setRun_lightToFalse_restoresTheFullRules', () => {
  const light = unsignedLight();
  const restored = lightOff(light);
  assert.equal(restored.run.light, false);
  assert.deepEqual(gate(restored), gate(unsignedFull()), 'a later full run reads exactly as a run that was never light');
  assert.deepEqual(Object.keys(gate(restored)), FULL_KEYS);
  const byAgent = E.applyPatch(light, [{ op: 'set-run', light: false }], agent, { now: LATER });
  assert.equal(byAgent.errors.length, 1, 'only a person or a fixture owner changes light');
  assert.equal(byAgent.state.run.light, true);
});

test('handoffBlueprint_lightUnsigned_statusAndFlag', (t) => {
  const state = unsignedLight();
  const bp = E.handoffBlueprint(state, E.compute(state, { now: NOW }), { now: NOW });
  assert.equal(bp.project.project_status, LIGHT);
  assert.equal(bp.sources.pre_sdd.approval_status, 'light_unsigned');
  assert.deepEqual([bp.governance.pre_sdd_gate, bp.governance.gate_status, bp.governance.authorized_to_start_sdd, bp.governance.authorized_for_light_sdd], ['G2', 'light_unsigned', false, true]);
  assert.deepEqual(Object.keys(bp.governance), ['pre_sdd_gate', 'gate_status', 'signoffs', 'conditions', 'exceptions', 'approved_at', 'authorized_to_start_sdd', 'authorized_for_light_sdd']);
  assert.equal(bp.validation.export_status, 'provisional');
  const signed = lightOn(approvedState());
  const sbp = E.handoffBlueprint(signed, E.compute(signed, { now: NOW }), { now: NOW });
  assert.deepEqual([sbp.governance.gate_status, sbp.governance.authorized_to_start_sdd, Object.hasOwn(sbp.governance, 'authorized_for_light_sdd')], ['approved', true, false]);
  assert.deepEqual(sbp, E.handoffBlueprint(approvedState(), E.compute(approvedState(), { now: NOW }), { now: NOW }), 'signed by a person, a light run writes the full blueprint');
  const full = unsignedFull();
  const fbp = E.handoffBlueprint(full, E.compute(full, { now: NOW }), { now: NOW });
  assert.deepEqual([fbp.project.project_status, fbp.governance.gate_status, Object.hasOwn(fbp.governance, 'authorized_for_light_sdd')], ['G2', 'provisional', false]);
  const schema = validateWithSchema(SCHEMA, bp);
  if (schema.skipped) return t.skip(schema.skipped);
  assert.deepEqual(schema.errors, []);
  assert.deepEqual(validateWithSchema(SCHEMA, sbp).errors, []);
  const audit = auditBlueprints(VALIDATOR, [bp, sbp], studioDir);
  assert.deepEqual(audit.results.map((r) => r.failures), [[], []]);
});

test('fragments_lightUnsigned_gateAndHandoffShowTheLightStatus', () => {
  const state = apply(unsignedLight(), [{ op: 'check', id: 'G3-01', status: 'Open' }]);
  const model = E.compute(state, { now: NOW });
  const f = E.fragments(state, model, { now: NOW });
  assert.ok(f['11-gate.md'].includes(`**Gate label:** ${LIGHT}`));
  assert.ok(f['11-gate.md'].includes('**Authorized to start the SDD:** No'));
  assert.ok(f['11-gate.md'].includes(`**Authorized for a light SDD only (${LIGHT}):** Yes`));
  const locked = f['12-locked-items.md'];
  assert.ok(locked.includes(`**${LIGHT}:** this Pre-SDD may feed a light SDD only.`));
  assert.ok(locked.includes('| What G3 still needs |'));
  for (const key of ROLES) assert.ok(locked.includes(`| ${label(key)} has not signed. |`), key);
  assert.ok(locked.includes('| G3-01 is Open: '));
  assert.equal(model.gate.g3.problems.every((p) => locked.includes(p.replace(/\|/g, '\\|').replace(/</g, '&lt;'))), true);
  const full = unsignedFull();
  const ff = E.fragments(full, E.compute(full, { now: NOW }), { now: NOW });
  assert.equal(/light SDD|Light - unsigned/.test(Object.values(ff).join('\n')), false);
  const signed = lightOn(approvedState());
  const sf = E.fragments(signed, E.compute(signed, { now: NOW }), { now: NOW });
  const { '02-classification.md': lightCut, ...signedRest } = sf;
  const { '02-classification.md': fullCut, ...fullRest } = E.fragments(approvedState(), E.compute(approvedState(), { now: NOW }), { now: NOW });
  assert.deepEqual(signedRest, fullRest, 'signed by a person, a light run writes the full gate and handoff fragments');
  assert.ok(lightCut.includes('Not given in a light run') && !fullCut.includes('Not given in a light run'), 'the existing light cut stays');
});

test('previewFiles_lightUnsigned_manifestAndPreviewCarryTheFlag', () => {
  const state = unsignedLight();
  const files = E.previewFiles(state, E.compute(state, { now: NOW }), { now: NOW });
  const manifest = JSON.parse(files['manifest.json']);
  assert.deepEqual([manifest.gate_label, manifest.authorized_to_start_sdd, manifest.authorized_for_light_sdd], [LIGHT, false, true]);
  assert.ok(files['Pre-SDD-preview.md'].includes(`**Gate:** ${LIGHT}; **authorized to start the SDD:** No; **authorized for a light SDD only:** Yes;`));
  const full = unsignedFull();
  const ffiles = E.previewFiles(full, E.compute(full, { now: NOW }), { now: NOW });
  assert.equal(Object.hasOwn(JSON.parse(ffiles['manifest.json']), 'authorized_for_light_sdd'), false);
  assert.equal(ffiles['Pre-SDD-preview.md'].includes('light SDD'), false);
});

test('cli_validate_lightUnsigned_namesTheLightStatus', (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'pre sdd light '));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const write = (name, state) => { const path = join(dir, name); writeFileSync(path, `${JSON.stringify(state, null, 2)}\n`); return path; };
  const run = (path) => spawnSync(process.execPath, [CLI, 'validate', path, '--now', NOW], { encoding: 'utf8', windowsHide: true });
  const light = run(write('light.json', unsignedLight()));
  assert.equal(light.status, 0, light.stdout + light.stderr);
  assert.ok(light.stdout.includes(`PASS state compute: gate ${LIGHT}, not authorized to start the SDD; ${LIGHT}: it may feed a light SDD only`), light.stdout);
  const full = run(write('full.json', unsignedFull()));
  assert.equal(full.status, 0, full.stdout + full.stderr);
  assert.ok(full.stdout.includes('PASS state compute: gate G2, not authorized to start the SDD\n'), full.stdout);
});

const OPEN_FACTS = [
  { op: 'set', entry: 'HDR-02.1', value: null, owner_name: '', due: '' },
  { op: 'set', entry: 'BUS-02.1', owner_name: '', due: '' },
];
const DT01 = 'DT-01 STOP: HDR-02.1 is Open, so the business outcome or its owner is missing; identify the owner and the success criterion before the Pre-SDD goes on.';
const FACTS = ['HDR-02.1 is Open.', 'HDR-02.1 is Open without an owner name and a due date (YYYY-MM-DD).', 'BUS-02.1 is Open without an owner name and a due date (YYYY-MM-DD).', DT01];
const factsFull = () => apply(unsignedFull(), OPEN_FACTS);
const factsLight = () => lightOn(factsFull());

test('gateStatus_lightPersonOnlyFactsOpen_lightUnsignedAndListed', () => {
  const got = gate(factsLight());
  assert.deepEqual(Object.keys(got), LIGHT_KEYS);
  assert.deepEqual([got.g0, got.g1, got.g2], [{ met: true, missing: [] }, { met: true, missing: [] }, { result: 'shortlist', missing: [] }]);
  assert.deepEqual([got.label, got.authorized, got.lightAuthorized, got.g3.status], [LIGHT, false, true, 'Not signed']);
  assert.deepEqual(got.lightFacts, FACTS);
  assert.match(got.g3.problems[0], /^Facts only a person gives are still open in this light run/);
  const state = factsLight();
  assert.deepEqual([state.register.header['HDR-02'][0].status, state.register.header['HDR-02'][0].owner_name ?? null], ['Open', null], 'nothing is invented');
});

test('gateStatus_personOnlyFactsOpenWithoutLight_readsExactlyAsToday', () => {
  const got = gate(factsFull());
  assert.deepEqual(Object.keys(got), FULL_KEYS);
  assert.deepEqual([got.g0.met, got.g0.missing, got.g1.met, got.g2.result, got.g3.status, got.label, got.authorized], [false, ['HDR-02.1 is Open.'], false, 'blocker', 'Blocked', 'Draft', false]);
  const lead = gate(apply(unsignedFull(), [{ op: 'set', entry: 'HDR-04.1', value: null, owner_name: '', due: '' }]));
  assert.deepEqual([lead.g0.met, lead.label], [false, 'Draft']);
  const owners = gate(apply(unsignedFull(), [OPEN_FACTS[1]]));
  assert.deepEqual([owners.g0.met, owners.g1.met, owners.label], [true, false, 'G0']);
  assert.deepEqual(gate(lightOff(factsLight())), got, 'set-run light false gives today\'s full rules again');
});

test('gateStatus_lightNonFactG0RowOpen_stillHoldsG0', () => {
  const got = gate(lightOn(apply(unsignedFull(), [{ op: 'set', entry: 'BUS-01.1', value: null }])));
  assert.deepEqual([got.g0.met, got.label, Object.hasOwn(got, 'lightAuthorized')], [false, 'Draft', false]);
});

test('gateStatus_lightFactsGivenLater_fullRulesForG0AndG1', () => {
  const given = apply(factsLight(), [{ op: 'set', entry: 'HDR-02.1', value: 'Jane Doe' }, ...['HDR-02.1', 'BUS-02.1'].map((entry) => ({ op: 'set', entry, owner_name: 'Dana Reyes', due: '2026-12-01' }))]);
  const got = gate(given);
  assert.deepEqual([got.label, got.lightFacts, got.g3.problems[0]], [LIGHT, [], `${label(ROLES[0])} has not signed.`]);
  const signed = gate(apply(apply(given, E.G3_CHECKLIST.map((line) => ({ op: 'check', id: line.id, status: 'Done' }))), signOps(ROLES)));
  assert.deepEqual([signed.label, signed.authorized], ['G3 Approved', true]);
  const notSigned = gate(apply(factsLight(), signOps(ROLES)));
  assert.deepEqual([notSigned.label, notSigned.authorized, notSigned.g3.status], [LIGHT, false, 'Not signed'], 'signatures never approve G3 while a fact is open');
});

test('writers_lightPersonOnlyFacts_listFactsOnlyYouCanGive', (t) => {
  const state = factsLight();
  const model = E.compute(state, { now: NOW });
  const f = E.fragments(state, model, { now: NOW });
  for (const name of ['11-gate.md', '12-locked-items.md']) {
    assert.ok(f[name].includes('| Fact only a person gives |'), name);
    for (const fact of FACTS) assert.ok(f[name].includes(`| ${fact.replace(/</g, '&lt;')} |`), `${name}: ${fact}`);
  }
  assert.ok(f['10-validation.md'].includes('DT-01-STOP'), 'the validation fragment still reports the finding');
  const bp = E.handoffBlueprint(state, model, { now: NOW });
  assert.deepEqual([bp.governance.gate_status, bp.validation.export_status, bp.validation.blockers.map((b) => b.id)], ['light_unsigned', 'provisional', ['DT-01-STOP']]);
  const full = factsFull();
  const fbp = E.handoffBlueprint(full, E.compute(full, { now: NOW }), { now: NOW });
  assert.deepEqual([fbp.governance.gate_status, fbp.validation.export_status], ['draft', 'blocked']);
  const schema = validateWithSchema(SCHEMA, bp);
  if (schema.skipped) return t.skip(schema.skipped);
  assert.deepEqual(schema.errors, []);
});

test('writers_lightOpenFactRow_isListedAndHoldsNoGate', () => {
  const state = apply(unsignedLight(), [{ op: 'set', entry: 'CAP-10.1', value: null, owner_name: 'Dana Reyes', due: '2026-12-01' }]);
  const model = E.compute(state, { now: NOW });
  assert.deepEqual([model.gate.label, model.gate.lightFacts], [LIGHT, []]);
  const f = E.fragments(state, model, { now: NOW });
  for (const name of ['11-gate.md', '12-locked-items.md']) {
    assert.ok(f[name].includes('| CAP-10.1 is Open. |'), name);
    assert.ok(!f[name].includes('| HDR-07.1 is Open. |'), name);
  }
  const both = factsLight();
  const text = E.fragments(both, E.compute(both, { now: NOW }), { now: NOW })['12-locked-items.md'];
  const rows = text.split('| Fact only a person gives |')[1].split('\n').slice(2).filter((l) => l.startsWith('| '));
  assert.equal(new Set(rows).size, rows.length);
  assert.equal(rows.filter((l) => l.startsWith('| HDR-02.1 is Open')).length <= 2, true);
});

test('cli_validate_lightPersonOnlyFacts_notesEachFact', (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'pre sdd light facts '));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const path = join(dir, 'light.json');
  writeFileSync(path, `${JSON.stringify(factsLight(), null, 2)}\n`);
  const run = spawnSync(process.execPath, [CLI, 'validate', path, '--now', NOW], { encoding: 'utf8', windowsHide: true });
  assert.equal(run.status, 0, run.stdout + run.stderr);
  for (const fact of FACTS) assert.ok(run.stdout.includes(`NOTE state light: a fact only a person gives is open: ${fact}\n`), fact);
});
