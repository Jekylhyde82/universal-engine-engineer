import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const repo = fileURLToPath(new URL('../../', import.meta.url));
const base = '00ba1a63df96a6900eca4e0669363722749773d9';
const parent = 'extractions/quarantine';
const reviewed = {
  'syphon-evidence-and-pipeline': ['PARTIAL_ADAPTATION','Offline export format is supported; old ledger and CI remain held.'],
  'syphon-full-gateway-checkpoints': ['PARTIAL_ADAPTATION','Read-only checkpoint verification is supported; gateway, signing and deployment remain held.'],
  'syphon-gateway-security': ['HOLD','Product-specific auth and live bindings are not reconciled.'],
  'syphon-provider-foundation': ['REFERENCE_ONLY','Keep provider policy lineage, not the old browser routing runtime.'],
  'universal-capability-system': ['HOLD','Historical registry validation defect and overlap with current registry need reconciliation.'],
  'verification-agent-foundation': ['HOLD','Caller-supplied trust flags are not independent evidence.'],
};
const git = args => execFileSync('git', ['-C',repo,...args],{encoding:'utf8',maxBuffer:262144,timeout:5000,env:{PATH:process.env.PATH}});
function groups(rev) {
  const data=git(['ls-tree','-z',rev+':'+parent]);
  const out = new Map();
  for (const line of data.split('\0').filter(Boolean)) {
    const tab=line.indexOf('\t');
    const [mode,type,oid]=line.slice(0,tab).split(' ');
    if (mode!=='040000' || type!=='tree') throw Error('Unexpected extraction entry');
    out.set(line.slice(tab+1),oid);
  }
  return out;
}
const baseline=groups(base);
const current=groups('HEAD');
const names=[...new Set([...baseline.keys(),...current.keys()])].sort();
const rows=names.map(name=>{
  const id=current.get(name)??null;
  const pinned=baseline.get(name)??null;
  const same=id!==null && id===pinned;
  const [status,reason]=(same && reviewed[name]) || ['HOLD','New, changed or missing snapshot requires a fresh review.'];
  return {name,sourceTree:id,reviewedTree:pinned,disposition:status,reason};
});
console.log(JSON.stringify({format:'uee-universal-signature-legacy-intake-v1',sourceRevision:base,
  installsEnabled:false,deploymentsEnabled:false,executionOfSourceEnabled:false,rows},null,2));
