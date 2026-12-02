import test from 'node:test';
import assert from 'node:assert/strict';
import {createApiClient, resolveApiBase} from './api-client.js';
import {readFileSync} from 'node:fs';

test('Vercel builds use same-origin API requests even with an old API variable', () => {
  assert.equal(resolveApiBase('https://old.example/api', true), '');
  for (const file of ['../vercel.json', '../../vercel.json']) {
    const config=JSON.parse(readFileSync(new URL(file, import.meta.url)));
    assert.deepEqual(config.rewrites, [{source:'/api/:path*',destination:'https://businessiq-ts8j.onrender.com/api/:path*'}]);
  }
});

test('direct API addresses do not duplicate the /api prefix', () => {
  assert.equal(resolveApiBase(' https://api.example/api/// '), 'https://api.example');
  assert.equal(resolveApiBase(''), '');
  assert.throws(() => resolveApiBase('https://user:password@api.example'));
});

test('authorization, filters and multipart uploads survive API forwarding', async () => {
  const form=new FormData(); form.append('file',new Blob(['date,product']), 'sales.csv');
  const api=createApiClient({getToken:()=> 'test-token',fetchImpl:async (url,options)=>{
    assert.equal(url,'/api/imports/upload?branch=Main');
    assert.equal(options.headers.get('Authorization'),'Bearer test-token');
    assert.equal(options.headers.get('Content-Type'),null);
    assert.equal(options.body,form);
    assert.equal(options.cache,'no-store');
    return Response.json({id:'example'});
  }});
  assert.deepEqual(await (await api('/imports/upload?branch=Main',{method:'POST',body:form})).json(),{id:'example'});
});

test('binary reports stay readable and routing mistakes give useful errors', async () => {
  const pdf=createApiClient({fetchImpl:async()=>new Response('%PDF-1.4',{headers:{'Content-Type':'application/pdf'}})});
  assert.equal(await (await pdf('/reports/pdf')).text(),'%PDF-1.4');
  const badRoute=createApiClient({fetchImpl:async()=>new Response('<html/>',{headers:{'Content-Type':'text/html'}})});
  await assert.rejects(badRoute('/dashboard'),/routing configuration/);
  const unavailable=createApiClient({fetchImpl:async()=>new Response('Starting',{status:503})});
  await assert.rejects(unavailable('/auth/demo',{method:'POST'}),/starting up/);
});
