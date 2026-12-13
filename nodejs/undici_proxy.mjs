/**
 * Node.js Undici ProxyAgent example against IPCrazy's Dynamic Residential gateway.
 * Gateway: gate.ipcrazy.com:2000  |  Docs: https://docs.ipcrazy.com
 */
import 'dotenv/config';
import { ProxyAgent, fetch } from 'undici';

const user = encodeURIComponent(process.env.IPCRAZY_DYNAMIC_USER || '');
const pass = encodeURIComponent(process.env.IPCRAZY_DYNAMIC_PASS || '');

if (!user || !pass) {
  console.error('Set IPCRAZY_DYNAMIC_USER and IPCRAZY_DYNAMIC_PASS in .env first.');
  process.exit(1);
}

const dispatcher = new ProxyAgent(`http://${user}:${pass}@gate.ipcrazy.com:2000`);

try {
  const res = await fetch('https://ipcrazy.com/api/v1/ip', { dispatcher });
  if (!res.ok) {
    throw new Error(`Unexpected HTTP ${res.status}`);
  }
  const data = await res.json();
  console.log('Verified IPCrazy dynamic exit:', data);
} finally {
  await dispatcher.close();
}
