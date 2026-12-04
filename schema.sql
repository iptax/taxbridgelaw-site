-- Cloudflare D1 建表语句
-- 在 Cloudflare 控制台 → Workers & Pages → D1 → 选中数据库 → Console 中粘贴执行。
-- 本文件可重复执行：所有语句均为 CREATE TABLE IF NOT EXISTS，不会覆盖已有数据。

-- ① 页面浏览表（原有维度：PV / UV / 趋势 / 来源 / 地区 / 热门页面）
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

-- ② 阅读参与表（新增维度：停留 / 滚动 / 互动 / 内容深度 / 设备画像）
-- 每个页面浏览在离开时上报一行，只存汇总数字，不存点击明细或个人身份信息。
CREATE TABLE IF NOT EXISTS engagement (
  id      INTEGER PRIMARY KEY AUTOINCREMENT,
  ts      INTEGER NOT NULL,
  day     TEXT    NOT NULL,
  path    TEXT    NOT NULL,
  visitor TEXT    NOT NULL,
  dur     INTEGER NOT NULL DEFAULT 0,  -- 停留秒数，上限 600
  scroll  INTEGER NOT NULL DEFAULT 0,  -- 最大滚动百分比 0-100
  cta     INTEGER NOT NULL DEFAULT 0,  -- 咨询类按钮点击次数（电话/微信/预约/语言切换）
  nav     INTEGER NOT NULL DEFAULT 0,  -- 站内页面跳转点击次数
  depth   INTEGER NOT NULL DEFAULT 1,  -- 本次会话中的第几页（会话浏览深度）
  dev     TEXT    NOT NULL DEFAULT ''  -- mobile / tablet / desktop
);
CREATE INDEX IF NOT EXISTS idx_eng_day ON engagement(day);
CREATE INDEX IF NOT EXISTS idx_eng_visitor ON engagement(visitor, ts);
