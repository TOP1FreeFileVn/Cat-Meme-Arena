-- D1 database for the online part (binding DB). Apply: npx wrangler d1 execute catarena --file cloudflare/schema.sql [--local | --remote]
CREATE TABLE IF NOT EXISTS cats (
  id TEXT PRIMARY KEY,            -- 10 hex
  key TEXT NOT NULL,              -- the player's secret for status / update
  state TEXT NOT NULL,            -- pending | approved | rejected
  reason TEXT NOT NULL DEFAULT '',
  name TEXT NOT NULL,
  say TEXT NOT NULL DEFAULT '',
  code TEXT NOT NULL,             -- share code: stats and moves
  look TEXT NOT NULL DEFAULT '{}',-- JSON: rim, aura, accessories (cleaned to the fixed catalogue)
  time INTEGER NOT NULL,
  drawn INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS cats_state ON cats (state, time);
-- players' reports of approved cats; one per address per cat, 3 of them send the cat back to review (api/report)
CREATE TABLE IF NOT EXISTS reports (cat_id TEXT NOT NULL, who TEXT NOT NULL, reason TEXT NOT NULL, t INTEGER NOT NULL, PRIMARY KEY (cat_id, who));
CREATE TABLE IF NOT EXISTS hits (ip TEXT NOT NULL, t INTEGER NOT NULL);   -- submissions per address in the last hour
CREATE INDEX IF NOT EXISTS hits_ip ON hits (ip, t);

-- Accounts (owner 2026-12-02: "làm đăng nhập google facebook hoặc đn kiểu bình thường xây cơ sở dữ liệu local trước")
CREATE TABLE IF NOT EXISTS users (
  id TEXT PRIMARY KEY,            -- 16 hex
  email TEXT UNIQUE,              -- lower case; may be NULL for a Facebook account without email
  name TEXT NOT NULL DEFAULT '',
  pass TEXT,                      -- pbkdf2$<iterations>$<salt hex>$<hash hex>; NULL for Google / Facebook only accounts
  created INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS identities (          -- Google / Facebook account linked to a user
  provider TEXT NOT NULL, sub TEXT NOT NULL, user_id TEXT NOT NULL, PRIMARY KEY (provider, sub)
);
CREATE TABLE IF NOT EXISTS sessions (            -- id = sha256 of the cookie value, so a database leak gives no working cookie
  id TEXT PRIMARY KEY, user_id TEXT NOT NULL, expires INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS sessions_user ON sessions (user_id);
CREATE TABLE IF NOT EXISTS saves (               -- the player's game save (cat, coins, owned items), same shape as localStorage
  user_id TEXT PRIMARY KEY, data TEXT NOT NULL, updated INTEGER NOT NULL
);
