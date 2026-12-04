import { createPublicKey } from 'node:crypto';
import { constants } from 'node:fs';
import { open } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';
import { verifyEvidenceExport } from './legacy-export.mjs';
import { verifyEvidenceCheckpoint } from './legacy-checkpoint.mjs';

const MAX_EXPORT = 8 * 1024 * 1024;
const MAX_RECORDS = 4096;
const HASH = /^[a-f0-9]{64}$/;

async function boundedRead(path, limit) {
  // Explicit local files only; don't follow a symlink at the supplied file or block on a FIFO.
  const fd = await open(path, constants.O_RDONLY | constants.O_NONBLOCK | constants.O_NOFOLLOW);
  try {
    const info = await fd.stat();
    if (!info.isFile() || info.size > limit) throw Error('INVALID_LOCAL_FILE');
    const buffer = Buffer.alloc(limit + 1);
    let total = 0;
    while (total < buffer.length) {
      const { bytesRead } = await fd.read(buffer, total, buffer.length - total, null);
      if (!bytesRead) break;
      total += bytesRead;
    }
    if (total > limit) throw Error('LOCAL_FILE_LIMIT');
    return new TextDecoder('utf-8', { fatal: true }).decode(buffer.subarray(0, total));
  } finally { await fd.close(); }
}

export async function auditLegacyExport({ exportPath, checkpointPath, trustedPublicKeyPath, trustedPreviousDigest }) {
  if (trustedPreviousDigest !== null && (typeof trustedPreviousDigest !== 'string' || !HASH.test(trustedPreviousDigest))) throw Error('EXTERNAL_ANCHOR_REQUIRED');
  const publicKeyPem = await boundedRead(trustedPublicKeyPath, 4096);
  if (!/^-----BEGIN PUBLIC KEY-----\r?\n[A-Za-z0-9+/=\r\n]+-----END PUBLIC KEY-----\s*$/.test(publicKeyPem)) throw Error('PUBLIC_KEY_REQUIRED');
  const publicKey = createPublicKey(publicKeyPem);
  if (publicKey.asymmetricKeyType !== 'ed25519') throw Error('ED25519_KEY_REQUIRED');
  const checkpoint = JSON.parse(await boundedRead(checkpointPath, 16 * 1024));
  const anchor = verifyEvidenceCheckpoint(checkpoint, publicKey, trustedPreviousDigest);
  const bundle = JSON.parse(await boundedRead(exportPath, MAX_EXPORT));
  if (!Array.isArray(bundle?.records) || bundle.records.length > MAX_RECORDS) throw Error('EXPORT_RECORD_LIMIT');
  if (bundle.ledgerMonth !== anchor.ledgerMonth) throw Error('CHECKPOINT_MONTH_MISMATCH');
  const verified = verifyEvidenceExport(bundle, anchor);
  return { format: 'uee-legacy-evidence-audit-v1', result: 'MATCHES_PROVIDED_TRUST_ANCHOR',
    month: anchor.ledgerMonth, records: verified.verifiedRecords, headSha256: verified.hash,
    checkpointSha256: anchor.checkpointSha256 };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [exportPath, checkpointPath, trustedPublicKeyPath, previous, ...extra] = process.argv.slice(2);
  if (!trustedPublicKeyPath || !previous || extra.length) {
    console.error('Usage: node verify.mjs EXPORT.json CHECKPOINT.json TRUSTED-PUBLIC.pem genesis|PREVIOUS_SHA256');
    process.exitCode = 2;
  } else {
    auditLegacyExport({ exportPath, checkpointPath, trustedPublicKeyPath, trustedPreviousDigest: previous === 'genesis' ? null : previous })
      .then(result => console.log(JSON.stringify(result)))
      .catch(() => { console.error('Legacy evidence rejected. Check the format, file bounds, and independently obtained trust anchor.'); process.exitCode = 1; });
  }
}
