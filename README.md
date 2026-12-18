# LKBA — lkba.pt

Site estático da LKBA em 5 línguas (EN na raiz, /pt, /es, /fr, /it).

- `content.py` — todos os textos (5 línguas), projetos, páginas legais
- `gen.py` — gera as páginas. `python3 gen.py --prod` escreve `public/` (o que o Vercel serve); sem `--prod` escreve `preview/` para pré-visualização
- `assets/` — CSS, JS (site.js formulários/cookies/newsletter, motion.js, film.js filme de scroll), imagens, `film/` e `film-m/` (sequência do filme, desktop e telemóvel)
- `api/submit.js` — função Vercel: formulários (contact, checkup, newsletter) → Brevo
- Variáveis no Vercel: `BREVO_API_KEY` (obrigatória), `BREVO_LIST_ID`, `NOTIFY_EMAIL`, `SENDER_EMAIL`

Para atualizar: editar `content.py`/`gen.py`/`assets`, correr `python3 gen.py --prod`, fazer commit de tudo (incluindo `public/`) e push. O Vercel publica sozinho.
