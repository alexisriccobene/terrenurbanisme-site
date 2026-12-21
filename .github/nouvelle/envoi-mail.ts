// Envoi d'un e-mail libre depuis contact@terrenurbanisme.com (SMTP OVH), réservé à l'administration (en-tête x-tu-admin).
// Une copie cachée part sur contact@terrenurbanisme.com pour garder la trace de l'envoi.
const enc = new TextEncoder(), dec = new TextDecoder();
function b64(s: string) { const b = enc.encode(s); let o = ''; for (let i = 0; i < b.length; i += 0x8000) o += String.fromCharCode(...b.subarray(i, i + 0x8000)); return btoa(o).replace(/.{76}/g, '$&\r\n'); }
function esc(s: string) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
async function envoyer(to: string[], subject: string, text: string) {
  const host = Deno.env.get('SMTP_HOST') || 'ssl0.ovh.net', port = Number(Deno.env.get('SMTP_PORT') || '465');
  const user = Deno.env.get('SMTP_USER') || 'contact@terrenurbanisme.com', pass = Deno.env.get('SMTP_PASSWORD') || '';
  const conn = await Deno.connectTls({ hostname: host, port });
  let buf = '';
  const read = async () => { const b = new Uint8Array(4096); for (;;) { const m = buf.match(/(?:^|\r\n)(\d{3}) [^\r\n]*\r\n$/); if (m) { buf = ''; return +m[1]; } const n = await conn.read(b); if (n === null) throw new Error('SMTP fermé'); buf += dec.decode(b.subarray(0, n)); } };
  const cmd = async (l: string, ok: number[]) => { await conn.write(enc.encode(l + '\r\n')); const c = await read(); if (!ok.includes(c)) throw new Error('SMTP ' + c + ' après ' + l.split(' ')[0]); };
  try {
    if (await read() !== 220) throw new Error('SMTP accueil');
    await cmd('EHLO terrenurbanisme.com', [250]);
    await cmd('AUTH LOGIN', [334]); await cmd(btoa(user), [334]); await cmd(btoa(pass), [235]);
    await cmd('MAIL FROM:<' + user + '>', [250]);
    for (const t of [...to, user]) await cmd('RCPT TO:<' + t + '>', [250, 251]);
    await cmd('DATA', [354]);
    const A = 'tu' + crypto.randomUUID().replace(/-/g, '');
    const hdr = (v: string) => '=?UTF-8?B?' + b64(v).replace(/\r\n/g, '') + '?=';
    const html = '<div style="font-family:Arial,sans-serif;font-size:14px;line-height:1.55;color:#222">' + esc(text).replace(/(https?:\/\/[^\s<]+)/g, '<a href="$1">$1</a>').replace(/\n/g, '<br>') + '</div>';
    const msg = ['From: ' + hdr('TerrenUrbanisme') + ' <' + user + '>', 'To: ' + to.join(', '), 'Reply-To: ' + user, 'Subject: ' + hdr(subject), 'Date: ' + new Date().toUTCString(),
      'Message-ID: <' + crypto.randomUUID() + '@terrenurbanisme.com>', 'MIME-Version: 1.0', 'Content-Type: multipart/alternative; boundary="' + A + '"', '',
      '--' + A, 'Content-Type: text/plain; charset="utf-8"', 'Content-Transfer-Encoding: base64', '', b64(text),
      '--' + A, 'Content-Type: text/html; charset="utf-8"', 'Content-Transfer-Encoding: base64', '', b64(html), '--' + A + '--', '', '.', ''].join('\r\n');
    await conn.write(enc.encode(msg));
    if (await read() !== 250) throw new Error('SMTP message refusé');
    try { await conn.write(enc.encode('QUIT\r\n')); } catch (_) {}
  } finally { try { conn.close(); } catch (_) {} }
}
Deno.serve(async (req) => {
  const key = Deno.env.get('ADMIN_KEY') || '';
  if (req.method !== 'POST' || !key || req.headers.get('x-tu-admin') !== key) return new Response('{"ok":false}', { status: 403 });
  try {
    const d = await req.json();
    const to = (Array.isArray(d.to) ? d.to : [d.to]).map((x: string) => String(x).trim()).filter((x: string) => /^[^\s@<>]+@[^\s@<>]+\.[a-z]{2,}$/i.test(x));
    if (!to.length || !d.subject || !d.text) return new Response('{"ok":false,"err":"champs"}', { status: 400 });
    await envoyer(to.slice(0, 10), String(d.subject), String(d.text));
    return new Response(JSON.stringify({ ok: true, to }), { headers: { 'content-type': 'application/json' } });
  } catch (e) { return new Response(JSON.stringify({ ok: false, err: String((e as Error)?.message || e) }), { status: 500 }); }
});
