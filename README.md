# EA UNSW website

The website of Effective Altruism UNSW, live at <https://eaunsw.com>. A static site on Cloudflare
Pages: every push to `main` deploys it.

The HTML pages in this folder are generated. Edit the sources in `src/`, then run:

```sh
python3 build.py          # writes every page
python3 tools/serve.py    # preview at http://127.0.0.1:4173/
```

How the site is put together, how to test it, and the content rules are in [CLAUDE.md](CLAUDE.md).

## Sign-up emails

The two form pages (fellowship sign-up, subcommittee) were removed on 17 Dec 2026, to be redone from
scratch. What is below is still in place for the new ones: a form posts to `/api/signup`, and each sign-up becomes two emails
from the club Gmail (effectivealtruismunsw@gmail.com): the answers to the club inbox (reply goes to
the person), and a confirmation to the person with a link to cancel. Cancelling emails the club
inbox again. Nothing is stored anywhere else.

Until the steps below are done, or if sending ever fails, the old forms fell back to opening the
visitor's own email app with their answers filled in.

One-time set-up (needs the club Google account and the Cloudflare account):

1. Signed in as the club Google account, go to <https://script.google.com>, make a new project
   called "EA UNSW mail relay", and paste in `mail-relay/Code.gs`.
2. Make a long random key, for example with `openssl rand -hex 32`. In the script, open Project
   Settings, Script Properties, and add `RELAY_KEY` with that key.
3. Deploy, New deployment, type Web app. Execute as: Me. Who has access: Anyone. Approve the Gmail
   permission it asks for, then copy the web app URL (it ends in `/exec`).
4. In Cloudflare, open the Pages project `ea-unsw-website`, Settings, Variables and Secrets,
   Production, and add two secrets: `MAIL_RELAY_URL` (the web app URL) and `MAIL_RELAY_KEY` (the
   same key). Redeploy (or push any commit) so the functions see them.
5. Test it by signing up on the live site with your own email.

Limits: a normal Gmail account can send about 100 emails a day through Apps Script, and each
sign-up uses two, so roughly 50 sign-ups a day. If the key ever leaks, change it in both places.
Changing it also stops old cancel links working, unless you set a separate `SIGNING_SECRET` secret
in Cloudflare that stays the same.

## Deploying

Push to `main`. The Cloudflare Pages project `ea-unsw-website` is connected to this repository, so
no Cloudflare credentials are needed and none are stored here. Fallback: `./deploy-pages.sh` deploys
the working tree with wrangler, reading `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` from
`~/.secrets.env`.
