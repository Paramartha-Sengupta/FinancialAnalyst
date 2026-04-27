# Setting up "Financial Portfolio Manager" on claude.ai web + mobile

A one-time setup so the same project (and the daily brief workflow) works on your phone and any browser.

**Time required:** ~10 minutes.
**Prerequisite:** This repo is already pushed to a GitHub repo you control. ✅

---

## Step 1 — Commit the new files (desktop, one minute)

The repo just gained two files: `CLAUDE.md` and `WEB_MOBILE_SETUP.md`. Commit and push them so the web project will pick them up.

```
cd "C:\Users\USER\OneDrive\Documents\Claude\Projects\Financial Portfolio Manager"
git add CLAUDE.md WEB_MOBILE_SETUP.md
git commit -m "Add CLAUDE.md and web/mobile setup guide"
git push
```

> If you wired up GitHub sync via the Claude desktop integration (not raw git), use whatever "Push to GitHub" / "Sync to remote" button you used originally. Just confirm the two new files appear in your GitHub repo before continuing.

---

## Step 2 — Create the Project on claude.ai

1. Open **https://claude.ai** in any browser, or the Claude mobile app.
2. Sign in as `psgitis@gmail.com`.
3. Left sidebar → **Projects** → **+ Create Project**.
4. Name: **Financial Portfolio Manager**.
5. Description (optional): *Paramartha's consolidated portfolio across INDmoney, Zerodha, Groww, MFs, US stocks.*
6. Click **Create**.

---

## Step 3 — Connect the GitHub repo as project knowledge

1. Inside the new project, find **Project knowledge** (right side panel, or "Add content" / "Connect" depending on layout).
2. Choose **Connect GitHub repository**.
3. If you have not previously authorized GitHub on claude.ai, the OAuth flow will open — approve the Anthropic GitHub app for your account or org.
4. Pick the repo where this folder lives.
5. **File selection:** select the entire repo, OR cherry-pick:
   - `CLAUDE.md` (must include)
   - `online-version-prompt.md`
   - `Consolidated_Indian_Equity_Holdings_2026-04-26.csv`
   - `Zerodha Holdings- Paramartha Sengupta.csv`
   - `Groww Holdings- Paramartha Sengupta.csv`
   - `Portfolio_Master_2026-04-25.csv`
   - `daily-briefs/` (whole folder)
6. Confirm and let it index. You should see the files appear in the project knowledge panel.

> ⚠️ **Sync is manual.** Every time you commit new daily briefs or update the portfolio CSV from the desktop, you'll need to come back to the project and click **Sync now** for the web/mobile app to see the new files.

---

## Step 4 — Set the project's custom instructions

The repo's `CLAUDE.md` is loaded as project knowledge, but Claude on web/mobile also reads a separate **"Custom Instructions"** field per project. Put a thin pointer there so the model always grounds in `CLAUDE.md`:

1. Project settings → **Custom instructions** (sometimes labeled "Set project instructions" or shown as a pencil/edit icon at the top of the project).
2. Paste:

```
You are Paramartha Sengupta's Financial Portfolio Manager.
Your canonical instructions are in CLAUDE.md in this project's knowledge — read it and follow it on every turn.
Default trigger phrase for the daily brief is: "Run today's brief".
After any portfolio recommendation, end with: "Not SEBI-registered. Educational, not financial advice."
```

3. Save.

---

## Step 5 — Connect INDmoney MCP on the web

This gives the web/mobile project the same live portfolio data the desktop has.

1. claude.ai → Settings (gear icon, top-right or in the left sidebar) → **Connectors** (or **Integrations**).
2. Click **Add custom connector** / **Add MCP server**.
3. Server URL: `https://mcp.indmoney.com/mcp`
4. Name it: **INDmoney**
5. Authorize / log in to INDmoney when prompted.
6. Once it shows **Connected**, go back to the project and ensure the connector is **enabled for this project** (toggle in the project's tools/connectors area).

> Connectors authorized on claude.ai work across web AND mobile automatically — you don't need to set this up twice.

---

## Step 6 — (Optional) Connect Slack on the web

Only do this if you want the web/mobile project to be able to send Slack DMs the way the desktop scheduled task does.

1. Settings → Connectors → **Slack** → Connect.
2. Authorize the Microsoft Slack workspace (`microsoft-sto8076.slack.com`).
3. In the project, enable Slack as a tool.

(If you skip this step, the daily brief on web/mobile will arrive as a chat message and a mobile push notification — which is usually enough.)

---

## Step 7 — Smoke test on mobile

1. Open the **Claude mobile app** on your phone.
2. Sign in with the same account.
3. Tap **Projects** → **Financial Portfolio Manager**.
4. Start a new chat and type:

   > Run today's brief

5. You should see Claude:
   - Pull market context (web search)
   - Reference your holdings from the synced CSVs
   - Optionally call INDmoney MCP for live numbers (if step 5 completed)
   - Produce the structured brief per `CLAUDE.md` §4

6. Mobile push notification confirms delivery.

---

## Step 8 — Daily routine (going forward)

| Surface | Daily action |
|---|---|
| **Desktop (Cowork)** | Scheduled task `daily-portfolio-brief` fires at 8:30 AM IST → Slack DM + saves `daily-briefs/YYYY-MM-DD-brief.md`. Then **commit + push** new brief to GitHub. |
| **Web / Mobile** | Open project → click **Sync now** on GitHub knowledge once a day → ask "Run today's brief" if you want a fresh on-the-go take. |

---

## Step 9 — Keep instructions in sync

When you change anything in `CLAUDE.md` (new baseline, changed broker rules, etc.):

1. Commit + push from desktop.
2. On claude.ai project → **Sync now** on the GitHub knowledge.
3. If you also edited the **Custom Instructions** field on web, mirror that change in `CLAUDE.md` so the desktop Cowork project sees it too.

The repo is the single source of truth. Both surfaces read from it.

---

## Troubleshooting

- **"Web project doesn't see my latest CSV."** → You forgot to click **Sync now** after pushing.
- **"INDmoney connector greyed out in project."** → Connector is authorized account-wide but not enabled for this specific project. Project → Tools → toggle it on.
- **"Mobile didn't push the response."** → Check phone notification permissions for the Claude app; check that you're signed into the same account.
- **"Connector limit reached."** → Free tier has a connector cap. Disable connectors not needed for this project.

---

*Last updated: 2026-04-27.*
