<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0"
  xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
  xmlns:s="http://www.sitemaps.org/schemas/sitemap/0.9">
<xsl:output method="html" encoding="UTF-8" indent="yes"/>

<xsl:template match="/">
<html lang="zh-CN">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>网站地图 · taxbridgelaw.com</title>
<style>
  :root{--cream:#f5f2ea;--paper:#fffdf8;--ink:#1a2b28;--muted:#5c6b66;--copper:#b07a3c;--line:#e3ddd0;--zh:#1f6b52;--en:#8a5a22}
  *{box-sizing:border-box}
  body{margin:0;background:var(--cream);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;line-height:1.6}
  .wrap{max-width:980px;margin:0 auto;padding:48px 24px 72px}
  header{border-bottom:2px solid var(--ink);padding-bottom:24px;margin-bottom:8px}
  .eyebrow{font-size:12px;letter-spacing:.14em;color:var(--copper);margin:0 0 10px;font-weight:700}
  h1{font-size:30px;margin:0 0 10px;letter-spacing:-.01em}
  .lead{color:var(--muted);font-size:14px;margin:0;max-width:720px}
  .lead code{background:#ece7db;padding:1px 6px;border-radius:4px;font-size:12px}
  .stats{display:flex;flex-wrap:wrap;gap:12px;margin:22px 0 8px}
  .stat{background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:12px 18px;min-width:110px}
  .stat b{display:block;font-size:24px;line-height:1.2}
  .stat span{font-size:12px;color:var(--muted)}
  section{margin-top:34px}
  h2{font-size:17px;margin:0 0 12px;padding-left:12px;border-left:4px solid var(--copper)}
  h2 small{font-weight:400;color:var(--muted);font-size:12px;margin-left:8px}
  .card{background:var(--paper);border:1px solid var(--line);border-radius:10px;overflow:hidden}
  table{width:100%;border-collapse:collapse;font-size:13px}
  th,td{text-align:left;padding:11px 14px;border-bottom:1px solid var(--line);vertical-align:middle}
  th{background:#f0ebe0;color:var(--muted);font-size:11px;letter-spacing:.06em;text-transform:uppercase;font-weight:700;white-space:nowrap}
  tr:last-child td{border-bottom:none}
  tr:hover td{background:#faf6ec}
  .num{color:#a9b0ac;width:38px;font-variant-numeric:tabular-nums}
  .url a{color:var(--ink);text-decoration:none;word-break:break-all}
  .url a:hover{color:var(--copper);text-decoration:underline}
  .tag{display:inline-block;font-size:11px;font-weight:700;padding:2px 9px;border-radius:20px;white-space:nowrap}
  .tag.zh{color:var(--zh);background:#e3f0ea}
  .tag.en{color:var(--en);background:#f5e9d9}
  .pri{font-variant-numeric:tabular-nums;color:var(--copper);font-weight:700}
  .freq,.mod{color:var(--muted);white-space:nowrap}
  .note{margin-top:40px;padding-top:18px;border-top:1px solid var(--line);font-size:12px;color:var(--muted)}
  @media(max-width:640px){
    .wrap{padding:28px 14px 48px}
    h1{font-size:23px}
    th,td{padding:9px 8px;font-size:12px}
    .freq,.mod{display:none}
  }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <p class="eyebrow">SITEMAP · 网站地图</p>
    <h1>成都税务律师 · 网站页面清单</h1>
    <p class="lead">本页由 <code>sitemap.xml</code> 自动生成，供搜索引擎抓取与访客查阅。共收录
      <xsl:value-of select="count(/s:urlset/s:url)"/> 个页面，分为中文栏目、律师专栏文章与英文版三部分。</p>
  </header>

  <div class="stats">
    <div class="stat"><b><xsl:value-of select="count(/s:urlset/s:url)"/></b><span>页面总数</span></div>
    <div class="stat"><b><xsl:value-of select="count(/s:urlset/s:url[not(contains(s:loc,'/en/')) and not(contains(s:loc,'/blog/'))])"/></b><span>中文栏目</span></div>
    <div class="stat"><b><xsl:value-of select="count(/s:urlset/s:url[contains(s:loc,'/blog/')])"/></b><span>专栏文章</span></div>
    <div class="stat"><b><xsl:value-of select="count(/s:urlset/s:url[contains(s:loc,'/en/')])"/></b><span>英文页面</span></div>
  </div>

  <!-- 中文栏目页 -->
  <section>
    <h2>中文栏目<small>首页、业务领域、律师介绍等</small></h2>
    <div class="card"><table>
      <thead><tr><th class="num">#</th><th>页面地址</th><th>语言</th><th>优先级</th><th>更新频率</th><th class="mod">最后修改</th></tr></thead>
      <tbody>
        <xsl:for-each select="/s:urlset/s:url[not(contains(s:loc,'/en/')) and not(contains(s:loc,'/blog/'))]">
          <xsl:call-template name="row"><xsl:with-param name="i" select="position()"/></xsl:call-template>
        </xsl:for-each>
      </tbody>
    </table></div>
  </section>

  <!-- 律师专栏文章 -->
  <section>
    <h2>律师专栏文章<small>税务法律专题</small></h2>
    <div class="card"><table>
      <thead><tr><th class="num">#</th><th>页面地址</th><th>语言</th><th>优先级</th><th>更新频率</th><th class="mod">最后修改</th></tr></thead>
      <tbody>
        <xsl:for-each select="/s:urlset/s:url[contains(s:loc,'/blog/') and not(contains(s:loc,'/en/'))]">
          <xsl:call-template name="row"><xsl:with-param name="i" select="position()"/></xsl:call-template>
        </xsl:for-each>
      </tbody>
    </table></div>
  </section>

  <!-- 英文版页面 -->
  <section>
    <h2>英文版页面<small>English · /en/</small></h2>
    <div class="card"><table>
      <thead><tr><th class="num">#</th><th>页面地址</th><th>语言</th><th>优先级</th><th>更新频率</th><th class="mod">最后修改</th></tr></thead>
      <tbody>
        <xsl:for-each select="/s:urlset/s:url[contains(s:loc,'/en/')]">
          <xsl:call-template name="row"><xsl:with-param name="i" select="position()"/></xsl:call-template>
        </xsl:for-each>
      </tbody>
    </table></div>
  </section>

  <p class="note">提示：本页是站点地图的可视化样式，搜索引擎读取的是原始 XML 数据。中英文对应页面已通过 hreflang 标注互相关联。</p>
</div>
</body>
</html>
</xsl:template>

<xsl:template name="row">
  <xsl:param name="i"/>
  <tr>
    <td class="num"><xsl:value-of select="$i"/></td>
    <td class="url"><a href="{s:loc}"><xsl:value-of select="s:loc"/></a></td>
    <td>
      <xsl:choose>
        <xsl:when test="contains(s:loc,'/en/')"><span class="tag en">EN</span></xsl:when>
        <xsl:otherwise><span class="tag zh">中文</span></xsl:otherwise>
      </xsl:choose>
    </td>
    <td class="pri"><xsl:value-of select="s:priority"/></td>
    <td class="freq"><xsl:value-of select="s:changefreq"/></td>
    <td class="mod"><xsl:value-of select="s:lastmod"/></td>
  </tr>
</xsl:template>

</xsl:stylesheet>
