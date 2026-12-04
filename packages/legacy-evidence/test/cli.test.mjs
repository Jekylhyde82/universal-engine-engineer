import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash, generateKeyPairSync, sign } from 'node:crypto';
import { mkdtemp, rm, symlink, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const cli = fileURLToPath(new URL('../src/verify.mjs', import.meta.url));
const month = '2026-10';
const prev = 'd'.repeat(64);
const digest = value => createHash('sha256').update(JSON.stringify(value)).digest('hex');

async function fixture(t) {
  const dir = await mkdtemp(join(tmpdir(), 'uee-legacy-test-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  const keys = generateKeyPairSync('ed25519');
  const payload = { sequence:1, operationId:'00000000-0000-4000-8000-000000000001',
    correlationId:'fixture', eventType:'ATTEMPTED', status:'ATTEMPTED',
    timestamp:'2026-10-30T02:00:00.000Z', provenance:{system:'ALLSPARX PRIME',producer:'gateway',environment:'test',deploymentId:'fixture'},
    actor:{type:'anonymous-origin',origin:'https://example.invalid'}, objective:'fixture', promptHmacSha256:'a'.repeat(64),
    provider:null, outcomeCode:'REQUEST_ACCEPTED', previousHash:'0'.repeat(64) };
  const record = {...payload, eventHash:digest(payload)};
  const cp = { format:'allsparx-signed-evidence-checkpoint-v1', ledgerMonth:month, sequence:1, hash:record.eventHash,
    previousCheckpointSha256:prev, issuedAt:'2026-11-01T00:00:00.000Z', algorithm:'Ed25519' };
  const signed = {...cp, signature:sign(null, Buffer.from(JSON.stringify(cp)), keys.privateKey).toString('base64')};
  const bundle = {format:'allsparx-evidence-export-v1',ledgerMonth:month,records:[record],checkpoint:{hash:'f'.repeat(64)}};
  const paths = ['export.json','checkpoint.json','pub.pem'].map(x=>join(dir,x));
  await Promise.all([writeFile(paths[0],JSON.stringify(bundle)),writeFile(paths[1],JSON.stringify(signed)),writeFile(paths[2],keys.publicKey.export({type:'spki',format:'pem'}))]);
  const run = (anchor=prev, args=paths) => spawnSync(process.execPath,[cli,...args,anchor],{timeout:5000,encoding:'utf8'});
  return {paths, bundle, keys, run, dir};
}

test('CLI verifies a pinned export and emits no underlying event content',async t=>{
  const {run}=await fixture(t); const p=run(); assert.equal(p.status,0,p.stderr);
  const out=JSON.parse(p.stdout);
  assert.equal(out.format,'uee-legacy-evidence-audit-v1');
  assert.equal(out.result,'MATCHES_PROVIDED_TRUST_ANCHOR');
  assert.equal(out.records,1); assert.ok(!p.stdout.includes('example.invalid'));
});
test('CLI rejects wrong prior anchor or an unrelated signing key',async t=>{
  const {run,paths}=await fixture(t);
  assert.equal(run('e'.repeat(64)).status,1); assert.equal(run('genesis').status,1);
  await writeFile(paths[2],generateKeyPairSync('ed25519').publicKey.export({type:'spki',format:'pem'}));
  assert.equal(run().status,1);
});
test('CLI rejects altered records and mismatched exports',async t=>{
  const {run,paths,bundle}=await fixture(t);
  bundle.records[0].outcomeCode='CHANGED'; await writeFile(paths[0],JSON.stringify(bundle));
  assert.equal(run().status,1);
  bundle.ledgerMonth='2026-09'; await writeFile(paths[0],JSON.stringify(bundle));
  assert.equal(run().status,1);
});
test('CLI rejects oversized and symlinked files and non-public keys',async t=>{
  const {run,paths,dir,keys}=await fixture(t);
  const link=join(dir,'linked.json'); await symlink(paths[0],link);
  assert.equal(run(prev,[link,...paths.slice(1)]).status,1);
  await writeFile(paths[2],keys.privateKey.export({type:'pkcs8',format:'pem'}));
  assert.equal(run().status,1);
  await writeFile(paths[2],keys.publicKey.export({type:'spki',format:'pem'}));
  await writeFile(paths[0],Buffer.alloc(8*1024**2+1));
  assert.equal(run().status,1);
});
