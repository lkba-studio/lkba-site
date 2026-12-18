// Vercel serverless function: recebe os formulários do site LKBA e envia para a Brevo.
// Variáveis de ambiente (Vercel → Settings → Environment Variables):
//   BREVO_API_KEY   (obrigatória)  chave da API da Brevo
//   BREVO_LIST_ID   (opcional)     número da lista "Newsletter LKBA" na Brevo
//   NOTIFY_EMAIL    (opcional)     para onde vão os pedidos   (por defeito contact@lukaoramas.com)
//   SENDER_EMAIL    (opcional)     remetente verificado na Brevo (por defeito contact@lukaoramas.com)

const SITE = "https://www.lkba.pt";
const FORMS = {
  contact: { subj: "Novo pedido de projeto", needEmail: true },
  checkup: { subj: "Novo pedido de check-up grátis", needEmail: true },
  newsletter: { subj: "Nova inscrição na newsletter", needEmail: true, subscribe: true },
};
const REPLY = {
  en: { req: ["We received your request · LKBA", "Thank you for getting in touch. We read every request personally and will reply within 1–2 business days."],
        ck: ["Your free check-up request · LKBA", "Thank you. We will look at your brand and send your check-up report within 5 business days."],
        nl: ["Welcome to LKBA notes", "Thank you for subscribing. You will receive practical ideas on branding and websites, at most once a month. You can unsubscribe at any time."],
        hi: "Hi", bye: "Luka · LKBA" },
  pt: { req: ["Recebemos o teu pedido · LKBA", "Obrigado pelo contacto. Lemos cada pedido pessoalmente e respondemos em 1 a 2 dias úteis."],
        ck: ["O teu pedido de check-up grátis · LKBA", "Obrigado. Vamos analisar a tua marca e enviar o relatório do check-up em até 5 dias úteis."],
        nl: ["Bem-vindo às notas da LKBA", "Obrigado pela subscrição. Vais receber ideias práticas sobre marca e websites, no máximo uma vez por mês. Podes cancelar a qualquer momento."],
        hi: "Olá", bye: "Luka · LKBA" },
  es: { req: ["Hemos recibido tu solicitud · LKBA", "Gracias por escribirnos. Leemos cada solicitud personalmente y respondemos en 1 a 2 días laborables."],
        ck: ["Tu solicitud de check-up gratuito · LKBA", "Gracias. Analizaremos tu marca y te enviaremos el informe en un máximo de 5 días laborables."],
        nl: ["Bienvenido a las notas de LKBA", "Gracias por suscribirte. Recibirás ideas prácticas sobre marca y webs, como mucho una vez al mes. Puedes darte de baja en cualquier momento."],
        hi: "Hola", bye: "Luka · LKBA" },
  fr: { req: ["Nous avons bien reçu votre demande · LKBA", "Merci de nous avoir écrit. Nous lisons chaque demande personnellement et répondons sous 1 à 2 jours ouvrés."],
        ck: ["Votre demande de check-up gratuit · LKBA", "Merci. Nous allons analyser votre marque et vous envoyer le rapport sous 5 jours ouvrés."],
        nl: ["Bienvenue dans les notes LKBA", "Merci pour votre inscription. Vous recevrez des idées concrètes sur l’image de marque et les sites web, une fois par mois au plus. Désinscription possible à tout moment."],
        hi: "Bonjour", bye: "Luka · LKBA" },
  it: { req: ["Abbiamo ricevuto la tua richiesta · LKBA", "Grazie per averci scritto. Leggiamo ogni richiesta personalmente e rispondiamo entro 1–2 giorni lavorativi."],
        ck: ["La tua richiesta di check-up gratuito · LKBA", "Grazie. Analizzeremo il tuo brand e ti invieremo il report entro 5 giorni lavorativi."],
        nl: ["Benvenuto nelle note di LKBA", "Grazie per l’iscrizione. Riceverai idee pratiche su brand e siti web, al massimo una volta al mese. Puoi annullare l’iscrizione in qualsiasi momento."],
        hi: "Ciao", bye: "Luka · LKBA" },
};
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const clip = (s, n) => String(s ?? "").slice(0, n);
const isEmail = (s) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(s || "");

// anti-robô: os spammers enviam nomes/textos com letras ao acaso e datas no telefone
const randomish = (s) => {
  s = String(s || "").trim();
  if (s.length < 6 || /\s/.test(s) || /[.@/:]/.test(s)) return false;     // emails, links e textos normais passam
  const innerCaps = (s.slice(1).match(/[A-Z]/g) || []).length;
  const hasDigit = /\d/.test(s), hasLetter = /[a-z]/i.test(s);
  return innerCaps >= 3 || (hasDigit && hasLetter && s.length >= 8) || (s.length >= 25);
};
function looksLikeBot(p, fields) {
  const name = String(p.name || "").trim();
  if (name && (randomish(name) || /\d/.test(name))) return true;
  const vals = fields.map(([, v]) => String(v || ""));
  if (vals.some((v) => /\b(19|20)\d{2}-\d{2}-\d{2}\b/.test(v))) return true;       // "telefone" que é uma data
  if (vals.filter(randomish).length >= 2) return true;                              // vários campos aleatórios
  return false;
}

async function brevo(path, body, key) {
  const r = await fetch("https://api.brevo.com/v3" + path, {
    method: "POST",
    headers: { "api-key": key, "content-type": "application/json", accept: "application/json" },
    body: JSON.stringify(body),
  });
  if (!r.ok && r.status !== 204) {
    const t = await r.text().catch(() => "");
    throw new Error(`Brevo ${path} ${r.status}: ${t.slice(0, 300)}`);
  }
}

module.exports = async (req, res) => {
  if (req.method !== "POST") return res.status(405).json({ ok: false });
  const key = process.env.BREVO_API_KEY;
  if (!key) return res.status(500).json({ ok: false, error: "missing BREVO_API_KEY" });

  let p = req.body;
  if (typeof p === "string") { try { p = JSON.parse(p); } catch { p = {}; } }
  p = p || {};

  // anti-spam: campo escondido preenchido ou envio demasiado rápido → fingir sucesso
  if (p.website || !(Number(p.elapsed) >= 2500)) return res.status(200).json({ ok: true });

  const cfg = FORMS[p.form];
  if (!cfg) return res.status(400).json({ ok: false, error: "form" });
  const email = clip(p.email, 200).trim();
  if (!isEmail(email)) return res.status(400).json({ ok: false, error: "email" });
  if (!cfg.subscribe && !p.legal) return res.status(400).json({ ok: false, error: "consent" });
  if (cfg.subscribe && !p.marketing) return res.status(400).json({ ok: false, error: "consent" });
  const phone = String(p.phone || "");
  if (!/^\+?\d{6,16}$/.test(phone)) return res.status(400).json({ ok: false, error: "phone" });

  const lang = REPLY[p.lang] ? p.lang : "en";
  const name = clip(p.name, 120).trim();
  const fields = Array.isArray(p.fields) ? p.fields.slice(0, 30).map(([k, v]) => [clip(k, 80), clip(v, 4000)]) : [];
  if (looksLikeBot(p, fields)) { console.log("bot blocked", p.form, clip(p.email, 80)); return res.status(200).json({ ok: true }); }
  const notify = process.env.NOTIFY_EMAIL || "contact@lukaoramas.com";
  const from = process.env.SENDER_EMAIL || "contact@lukaoramas.com";
  const when = new Date().toLocaleString("pt-PT", { timeZone: "Europe/Lisbon" });

  try {
    // 1. aviso interno com todos os dados
    const rows = fields.map(([k, v]) => `<tr><td style="padding:6px 14px 6px 0;color:#7A746C;vertical-align:top">${esc(k)}</td><td style="padding:6px 0;white-space:pre-wrap">${esc(v)}</td></tr>`).join("");
    await brevo("/smtp/email", {
      sender: { name: "Site LKBA", email: from },
      to: [{ email: notify }],
      replyTo: { email, name: name || email },
      subject: `${cfg.subj}${name ? " · " + name : ""}`,
      htmlContent: `<div style="font-family:Arial,sans-serif;font-size:15px;color:#3D3D3D"><h2 style="margin:0 0 12px;font-weight:400">${esc(cfg.subj)}</h2><table>${rows}</table>`
        + `<p><b>Newsletter:</b> ${p.marketing ? "sim, aceitou" : "não"} · <b>Privacidade/Termos:</b> ${p.legal ? "aceites" : "—"}</p>`
        + `<p style="color:#7A746C;font-size:12px">Página: ${esc(p.page)} · Idioma: ${lang.toUpperCase()} · ${esc(when)}</p></div>`,
    }, key);

    // 2. guardar contacto na Brevo (só com consentimento de marketing)
    if (p.marketing) {
      const listId = Number(process.env.BREVO_LIST_ID);
      const base = { email, updateEnabled: true, attributes: { SOURCE: "lkba.pt" } };
      if (name) base.attributes.FIRSTNAME = name;
      if (listId) base.listIds = [listId];
      const e164 = phone.startsWith("+") ? phone : "+" + phone;
      try { await brevo("/contacts", { ...base, attributes: { ...base.attributes, SMS: e164 } }, key); }
      catch (e) { await brevo("/contacts", base, key).catch((x) => console.error("contact failed", x.message)); }
    }

    // 3. resposta automática ao visitante, na língua do site
    const R = REPLY[lang];
    const [subject, text] = cfg.subscribe ? R.nl : (p.form === "checkup" ? R.ck : R.req);
    await brevo("/smtp/email", {
      sender: { name: "LKBA", email: from },
      to: [{ email, name: name || email }],
      subject,
      htmlContent: `<div style="font-family:Arial,sans-serif;font-size:15px;line-height:1.6;color:#3D3D3D;max-width:560px">`
        + `<p>${R.hi}${name ? " " + esc(name.split(" ")[0]) : ""},</p><p>${text}</p><p>${R.bye}</p>`
        + `<p style="color:#7A746C;font-size:12px;border-top:1px solid #E4DED2;padding-top:12px">LKBA · Branding & Design · Web · Social · <a href="${SITE}" style="color:#3D3D3D">lkba.pt</a></p></div>`,
    }, key).catch((e) => console.error("auto-reply failed", e.message));

    return res.status(200).json({ ok: true });
  } catch (e) {
    console.error(e.message);
    return res.status(502).json({ ok: false });
  }
};
