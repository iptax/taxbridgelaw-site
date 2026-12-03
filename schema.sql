-- Cloudflare D1 建表语句
-- 在 Cloudflare 控制台 → Workers & Pages → D1 → 选中数据库 → Console 中粘贴执行。
CREATE TABLE IF NOT EXISTS visits (
  id      INTEGER PRIMARY KEY AUTOINCREMENT,
  ts      INTEGER NOT NULL,
  day     TEXT    NOT NULL,
  path    TEXT    NOT NULL,
  title   TEXT,
  ref     TEXT,
  host    TEXT,
  visitor TEXT    NOT NULL,
  width   INTEGER,
  lang    TEXT,
  country TEXT
);
CREATE INDEX IF NOT EXISTS idx_visits_day ON visits(day);
CREATE INDEX IF NOT EXISTS idx_visits_visitor ON visits(visitor, path, ts);
