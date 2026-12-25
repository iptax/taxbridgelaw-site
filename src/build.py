# -*- coding: utf-8 -*-
"""成都税务律师网站 - 静态多页站点生成器
所有正文均写入 HTML 源码，不依赖 JavaScript 呈现。
"""
import os, json, shutil, html, re, hashlib, datetime, urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, '..', 'dist')
FRAG = os.path.join(ROOT, 'fragments')
ASSETS_SRC = os.path.join(ROOT, 'assets')

BASE = 'https://taxbridgelaw.com'
# 平台预览链接的 sharecode 仅在个别需要带参访问平台资源时使用；
# 正式域名上线后，canonical / OG / sitemap 一律不带该参数。
SHARECODE = 'IR7L32SO2F'

NAME = '曾太平'
FIRM = '上海中联（成都）律师事务所'
PHONE_DISPLAY = '139 0823 0232'
PHONE_TEL = '+8613908230232'
PHONE_DISPLAY_EN = '+86 ' + PHONE_DISPLAY
EMAIL = 'taiping.zeng@sgla.com'
ADDRESS = '四川省成都市金牛区蜀西路42号三泰魔方B1栋5-7层'
LICENSE = '15101200510622281'
WECHAT_ID = 'solonipr'
HOURS = '工作日 9:00–18:00'

# 首页「精选专题」兜底文章 slug：后台文章勾选「设为首页精选专题」时以后台为准；
# 未勾选时取本常量（内置文章）。如需在内置文章之间切换，改这一行即可。
HOME_FEATURED_SLUG = 'tax-audit-notice-first-step'

# 地域关键词：写入 JSON-LD keywords / llms.txt，供搜索引擎与 AI 读取（meta keywords 标签已移除）。
# 页面可见 title / H1 在"成都"前加"四川 · "强化地域信号；description / 正文保持原有口径。
KEYWORDS_ZH = ('四川税务律师,四川税务稽查律师,四川税务争议律师,四川涉税刑事辩护律师,'
               '四川企业税务合规律师,四川跨境税务律师,四川税务行政复议律师,'
               '成都税务律师,成都税务稽查律师,税务稽查应对,税务行政复议,涉税刑事辩护,企业税务合规')
KEYWORDS_EN = ('Sichuan tax lawyer, Sichuan tax audit lawyer, Sichuan tax dispute lawyer, '
               'Sichuan tax criminal defense lawyer, Sichuan corporate tax compliance lawyer, '
               'Sichuan cross-border tax lawyer, Chengdu tax lawyer, tax audit response, tax dispute resolution')

# ---------------------------------------------------------------- 代表案例（统一数据源）
# 说明：以下内容全部基于律师页已公开的案例描述重组，不新增金额、当事人、裁判结果等未经核实的事实。
# 「核心争议」「律师工作」「专业价值」只描述可公开的工作方法与关注点，具体案件事实以实际委托与脱敏核实为准。
CASES = [
    dict(
        no='01', title='重大工程项目亿元级税务争议专项服务',
        tags=['工程建设', '税务争议', '交易定性', '专项法律服务'],
        service='/tax-dispute/', service_name='税务争议处理',
        background='某重大工程项目在推进过程中发生税企争议，涉及税款逾亿元。项目周期长、参与主体多，交易背景与合同安排交织，争议并非单一申报口径问题。',
        dispute='争议核心在于项目交易的定性与计税事实如何确认——工程款、分包与设备材料等不同性质的款项，对应不同的税务处理；合同安排与实际履行之间是否存在差异，直接影响纳税义务的认定。',
        work='围绕项目交易背景、合同安排与纳税事实，逐项核对款项性质与对应凭据；梳理项目各阶段的合同与付款节点，形成可用于沟通的事实链条；在此基础上前置识别争议焦点，准备应对与沟通材料，并提供风险控制建议。',
        value='此类案件的关键不在单一数字，而在于先把交易结构还原清楚，再判断哪些事项存在说明空间、哪些需要进一步核实。事实链条一旦建立，后续沟通与救济才有共同基础。',
    ),
    dict(
        no='02', title='外贸企业出口退税合规整改专项服务',
        tags=['出口退税', '合规整改', '单证管理'],
        service='/tax-compliance/', service_name='企业税务合规与筹划',
        background='某外贸公司在出口退税环节面临合规整改需求。出口业务链条较长，涉及货源、单证、申报等多个环节，任一环节的资料缺口都可能影响退税的合规基础。',
        dispute='整改的核心问题是业务链条与单证、申报之间能否相互印证：出口业务是否真实发生、单证与货物流是否匹配、申报口径与业务流程是否一致。',
        work='结合出口业务链条、单证管理与申报流程开展合规自查；协助完善业务资料与单证归集，梳理各环节的责任分工；针对发现的问题给出整改顺序，并优化退税管理流程使其可持续执行。',
        value='合规整改的价值不只是应对一次检查，而是把"业务—单证—申报"三者的一致性固化为日常流程，降低后续再次出现同类问题的概率。',
    ),
    dict(
        no='03', title='科技公司合同纠纷中的千万级税款争议诉讼代理',
        tags=['合同纠纷', '税款承担', '诉讼代理'],
        service='/tax-dispute/', service_name='税务争议处理',
        background='某科技公司因合同纠纷引发千万级税款承担争议。争议不仅涉及合同双方的权利义务，还牵涉发票开具、付款安排与实际纳税义务的归属。',
        dispute='焦点集中在合同约定与法定纳税义务的关系：合同中对税费承担的约定能否改变法定纳税义务人；发票与付款安排如何影响责任认定；由此产生的损失应由哪一方承担。',
        work='代理诉讼并围绕上述焦点组织证据：核对合同条款与履行情况，比对发票开具与资金流向，厘清纳税义务的法定归属与合同约定的边界，据此提出责任划分意见。',
        value='合同可以约定税费由谁承担，但不能改变法定的纳税义务人——这一区分是此类争议的分析起点。把约定责任与法定责任分开论证，才能避免在诉讼中把两个层次混为一谈。',
    ),
    dict(
        no='04', title='科创企业技术成果转化「法律＋税务＋交易结构」综合服务',
        tags=['技术成果转化', '知识产权', '税务处理', '交易结构'],
        service='/tax-compliance/', service_name='企业税务合规与筹划',
        background='某科创企业推进技术成果转化，涉及知识产权安排、税务处理与交易结构设计。技术转让、许可与作价入股等不同路径，对应的税务后果差异明显。',
        dispute='难点在于三条线需要同时成立：知识产权权属与许可安排是否清晰、税务处理是否有对应依据、交易结构能否支撑商业目标。任一条线单独成立而整体不匹配，方案就难以落地。',
        work='提供知识产权、税务及交易结构一体化服务：先确认权属与技术成果的法律状态，再比对不同转化路径的税务处理与适用条件，最后结合商业目标确定结构安排，并提示落地环节的合规要点。',
        value='技术成果转化的专业价值来自跨领域协同——知识产权决定"能不能转"，税务决定"转的成本"，交易结构决定"怎么转才可持续"。三者需要一并设计，而非事后拼接。',
    ),
    dict(
        no='05', title='消费品牌税务筹划专项服务',
        tags=['消费品牌', '渠道模式', '税务筹划'],
        service='/tax-compliance/', service_name='企业税务合规与筹划',
        background='某消费品牌在渠道拓展、促销模式与供应链安排中需要税务筹划。业务形态变化较快，渠道与促销方式直接影响收入确认与票据安排。',
        dispute='筹划的关键不在寻找政策优惠，而在于业务安排是否有真实交易支撑：渠道与促销模式对应的收入性质如何认定、票据与资金流能否与业务实质一致、方案落地后能否持续合规执行。',
        work='结合品牌实际业务场景设计方案：梳理渠道与促销各环节的交易实质，比对不同安排的税务后果，明确适用条件与前提；同时关注方案落地后的执行与合规管理，提示需要留存的资料。',
        value='税务筹划的边界由交易实质决定。方案能否站得住，取决于商业目的是否合理、票据与资金是否匹配、适用条件是否真实成立——这三点比税负数字本身更值得优先确认。',
    ),
]
CASE_TITLES = [c['title'] for c in CASES]

# ---------------------------------------------------------------- 页面元数据
PAGES = {
  '/': dict(
    title='四川 · 成都税务律师曾太平｜税务稽查、税务争议与涉税刑事辩护',
    desc='曾太平律师，上海中联（成都）律师事务所律师，律师执业20年以上，具有律师、税务师、专利代理师三重专业资格，为企业及相关人员提供税务稽查应对、税务行政复议与诉讼、涉税刑事辩护、企业及跨境税务法律服务。',
    h1='成都税务律师 曾太平：专注税务稽查、税务争议与涉税刑事辩护',
    frag='home.html', og='hero-pen.webp', group='首页'),
  '/tax-audit/': dict(
    title='税务稽查应对｜四川 · 成都税务律师 曾太平',
    desc='成都税务稽查律师曾太平，为企业及其实际控制人、股东与高级管理人员处理《税务检查通知书》应对、账册核对、陈述申辩与稽查沟通。执业20年以上。电话 139 0823 0232。',
    h1='成都税务稽查律师：收到税务检查通知后，企业如何有序应对',
    frag='tax-audit.html', og='blog-1.webp', group='稽查'),
  '/tax-dispute/': dict(
    title='税务争议处理｜四川 · 成都税务律师 曾太平',
    desc='成都税务行政复议律师曾太平，处理税务处理决定、处罚决定的复议与行政诉讼，围绕事实认定、计税依据和程序组织证据。服务成都及四川企业，电话 139 0823 0232。',
    h1='成都税务争议律师：对税务处理或处罚决定不服，如何依法救济',
    frag='tax-dispute.html', og='blog-3.webp', group='争议'),
  '/tax-crime-defense/': dict(
    title='涉税刑事辩护｜四川 · 成都税务律师 曾太平',
    desc='成都涉税刑事辩护律师曾太平，处理虚开增值税专用发票、逃税罪、骗取出口退税罪等案件，财务负责人被经侦传唤时同步维护企业与个人权益。电话 139 0823 0232。',
    h1='成都涉税刑事辩护律师：企业与个人责任交织时，如何依法维护合法权益',
    frag='tax-crime-defense.html', og='blog-2.webp', group='刑事'),
  '/tax-compliance/': dict(
    title='企业税务合规与筹划｜四川 · 成都税务律师 曾太平',
    desc='成都企业税务合规律师曾太平，为成都及四川企业提供交易与票据流程梳理、股权转让税务、税务筹划法律风险评估。律师、税务师、专利代理师三重专业资格，电话 139 0823 0232。',
    h1='成都企业税务合规律师：在稽查之前识别交易与票据中的涉税风险',
    frag='tax-compliance.html', og='card-04.webp', group='合规'),
  '/cross-border-tax/': dict(
    title='跨境税务｜四川 · 成都税务律师 曾太平',
    desc='成都跨境税务律师曾太平，协助企业梳理非居民企业税务、跨境支付税务备案与涉外交易申报义务，服务成都及四川企业。律师、税务师、专利代理师三重专业资格，电话 139 0823 0232。',
    h1='成都跨境税务律师：梳理涉外交易与跨境资金往来的申报义务',
    frag='cross-border-tax.html', og='card-05.webp', group='合规'),
  '/lawyer/': dict(
    title='曾太平律师介绍｜四川 · 成都税务律师 曾太平',
    desc='曾太平律师，执业于上海中联（成都）律师事务所，具有法律、财税与工程技术复合背景，持有律师、税务师、专利代理师三重资格，曾任5A级税务师事务所执业税务师，核心业务涵盖税务稽查应对、税务争议解决、涉税刑事辩护、发票争议、出口退税及企业税务合规。咨询电话 139 0823 0232。',
    h1='曾太平律师：法律、财税与工程技术复合背景的税务律师',
    frag='lawyer.html', og='hero-pen.webp', group='律师'),
  '/referral/': dict(
    title='同行合作｜四川 · 成都税务律师 曾太平',
    desc='成都税务律师曾太平接受同行合作涉税案件，明确案件类型、分工方式、资料交接流程并尊重原代理关系。上海中联（成都）律师事务所，电话 139 0823 0232。',
    h1='同行合作：涉税稽查、争议与刑事案件的协同办案方式',
    frag='referral.html', og='hero-pen.webp', group='合作'),
  '/cases/': dict(
    title='代表性涉税案例｜税务稽查、税务争议与刑事风险－曾太平律师',
    desc='曾太平律师代表性涉税案例：重大工程项目亿元级税务争议、出口退税合规整改、合同纠纷中的千万级税款争议诉讼、技术成果转化综合服务与消费品牌税务筹划，按案件背景、核心争议、律师工作与专业价值整理。',
    h1='代表性涉税案例：从核心争议到律师工作',
    frag='cases.html', og='hero-pen.webp', group='案例'),
  '/guides/': dict(
    title='税务法律专题｜程序期限、行政复议与涉税刑事－曾太平律师',
    desc='税务法律专题索引：税务程序与关键期限、行政复议衔接与涉税刑事认定等专题，注明法律依据与最后审核日期，与服务页面相互对应。成都税务律师曾太平。',
    h1='税务法律专题：从具体法律问题入手',
    frag='guides.html', og='hero-pen.webp', group='专题'),
  '/guides/tax-procedure-deadlines/': dict(
    title='税务程序与关键期限｜稽查、复议、诉讼与听证－曾太平律师',
    desc='税务稽查、税务行政处罚、行政复议与行政诉讼的关键期限梳理：一般复议申请期限、纳税争议的清税或担保条件、当场处罚的复议前置、起诉期限与新旧《税务行政复议规则》衔接，注明法律依据与最后审核日期。',
    h1='税务程序与关键期限：先分清文书，再计算期限',
    frag='guide-deadlines.html', og='hero-pen.webp', group='专题'),
  '/faq/': dict(
    title='税务法律服务常见问题｜税务稽查、税务争议与涉税刑事',
    desc='税务稽查、税务争议、涉税刑事及律师委托常见问题解答，了解律师介入时机、法律服务方式、委托流程及相关注意事项。成都税务律师曾太平。电话 139 0823 0232。',
    h1='税务法律服务常见问题',
    frag='faq.html', og='hero-pen.webp', group='问答'),
  '/blog/': dict(
    title='律师专业文章｜税务稽查、争议、刑事与合规｜四川 · 成都税务律师 曾太平',
    desc='曾太平律师专业文章，按税务稽查应对、税务争议处理、涉税刑事辩护、企业税务合规与筹划、跨境税务五个领域整理，分享税务法律实务分析与典型问题研究。电话 139 0823 0232。',
    h1='律师专业文章',
    frag='blog.html', og='blog-1.webp', group='专栏'),
  '/blog/tax-audit-notice-first-step/': dict(
    title='收到税务检查通知书后，企业如何应对？｜四川 · 成都税务律师',
    desc='收到《税务检查通知书》后，企业首要动作是核查执法主体与文书、固定过程记录。本文梳理检查、审理、处理、处罚四个阶段的可介入节点，书面说明的证据边界，以及纳税争议双重前置、当场处罚复议前置等救济路径与司法裁判边界。成都税务律师曾太平。',
    h1='收到税务检查通知书后，企业如何应对？',
    frag='post-audit-notice.html', og='blog-1.webp', group='文章',
    area='税务稽查应对', article_type='实务解析',
    date='2026-12-24', modified='2026-12-24'),
  '/blog/virtual-invoice-criminal-risk/': dict(
    title='虚开增值税专用发票罪的认定边界｜四川 · 成都税务律师 曾太平',
    desc='并非所有票据流向不一致的情形都构成虚开。本文结合法释〔2024〕4号，梳理主观故意与客观行为的认定标准，以及企业票据流程的风险识别。',
    h1='什么情况下构成虚开增值税专用发票罪？企业关注哪些风险？',
    frag='post-virtual-invoice.html', og='blog-2.webp', group='文章',
    area='涉税刑事辩护', article_type='实务解析',
    date='2026-11-10', modified='2026-11-10'),
  '/blog/reconsideration-or-litigation/': dict(
    title='税务争议发生后，复议与诉讼如何选择？｜四川 · 成都税务律师',
    desc='税务处理决定与税务行政处罚在救济路径上存在重要区别——前者须经复议前置，后者可直接诉讼。本文分析两类决定的识别方法与期限计算。',
    h1='税务争议发生后，行政复议与行政诉讼应当如何选择？',
    frag='post-remedy.html', og='blog-3.webp', group='文章',
    area='税务争议处理', article_type='实务解析',
    date='2026-10-27', modified='2026-10-27'),
  '/contact/': dict(
    title='联系与预约咨询｜四川 · 成都税务律师 曾太平',
    desc='联系成都税务律师曾太平：电话 139 0823 0232，办公地址成都市金牛区蜀西路42号。服务成都及四川企业及其实际控制人、股东与高级管理人员处理涉税法律事务。',
    h1='联系与预约：先说眼前最紧要的事',
    frag='contact.html', og='hero-pen.webp', group='联系'),
  '/privacy/': dict(
    title='隐私政策｜四川 · 成都税务律师 曾太平',
    desc='成都税务律师网站隐私政策，说明联系表单收集的信息、使用目的、保存方式、微信与电话沟通的保密原则及联系方式。律所邮箱 taiping.zeng@sgla.com。',
    h1='隐私政策：您提交的信息如何被使用与保护',
    frag='privacy.html', og='hero-pen.webp', group='隐私'),
}

# ---------------------------------------------------------------- 英文版页面元数据
FIRM_EN = 'SGLA LAW FIRM'
EN_PAGES = {
  '/en/': dict(
    title='Chengdu Tax Lawyer Zeng Taiping | Tax Audits, Tax Disputes & Tax-Related Criminal Defense',
    desc='Chengdu tax lawyer Zeng Taiping, qualified as lawyer, tax accountant and patent agent, focuses on tax audit response, administrative reconsideration and litigation, tax-related criminal defense, corporate tax compliance and cross-border tax services for businesses and their actual controllers, shareholders and senior executives.',
    h1='Chengdu Tax Lawyer Zeng Taiping: Tax Audits, Tax Disputes and Criminal Defense in China',
    frag='en/home.html', og='hero-pen.webp', group='首页', lang='en'),
  '/en/tax-audit/': dict(
    title='Tax Audit Response | Chengdu Tax Lawyer Zeng Taiping',
    desc='Chengdu tax lawyer Zeng Taiping advises businesses and their actual controllers, shareholders and senior executives during tax authority examinations — from the scope of the notice to books, transaction records, written submissions and communication. Over 20 years in practice. Call +86 139 0823 0232.',
    h1='Tax audit response in Chengdu: how a business should respond to a tax inspection notice',
    frag='en/tax-audit.html', og='blog-1.webp', group='稽查', lang='en'),
  '/en/tax-dispute/': dict(
    title='Tax Dispute Resolution | Chengdu Tax Lawyer Zeng Taiping',
    desc='Chengdu tax dispute lawyer Zeng Taiping handles administrative reconsideration and litigation over tax assessments and penalties, building evidence around findings of fact, the tax base and procedure. Serving businesses in Chengdu and Sichuan. Call +86 139 0823 0232.',
    h1='Chengdu tax dispute lawyer: how to seek relief from a tax assessment or penalty',
    frag='en/tax-dispute.html', og='blog-3.webp', group='争议', lang='en'),
  '/en/tax-crime-defense/': dict(
    title='Tax-Related Criminal Defense | Chengdu Tax Lawyer Zeng Taiping',
    desc='Chengdu tax crime defense lawyer Zeng Taiping handles cases of falsified VAT invoices, tax evasion and export tax refund fraud, protecting corporate and individual interests when liability is intertwined. Call +86 139 0823 0232.',
    h1='Chengdu tax criminal defense: protecting lawful interests when corporate and individual liability intersect',
    frag='en/tax-crime-defense.html', og='blog-2.webp', group='刑事', lang='en'),
  '/en/tax-compliance/': dict(
    title='Corporate Tax Compliance & Planning | Chengdu Tax Lawyer Zeng Taiping',
    desc='Chengdu corporate tax compliance lawyer Zeng Taiping maps transaction, invoice and payment flows for businesses in Chengdu and Sichuan, identifying legal risk in share transfers and tax planning. Lawyer and tax accountant. Call +86 139 0823 0232.',
    h1='Chengdu corporate tax compliance: identifying tax risk in transactions and invoices before an audit',
    frag='en/tax-compliance.html', og='card-04.webp', group='合规', lang='en'),
  '/en/cross-border-tax/': dict(
    title='Cross-Border Tax Compliance | Chengdu Tax Lawyer Zeng Taiping',
    desc='Chengdu cross-border tax lawyer Zeng Taiping helps businesses map non-resident enterprise tax, tax recordation for cross-border payments and foreign-related filing duties. Lawyer and tax accountant. Call +86 139 0823 0232.',
    h1='Chengdu cross-border tax lawyer: clarifying filing duties for foreign-related transactions and cross-border payments',
    frag='en/cross-border-tax.html', og='card-05.webp', group='合规', lang='en'),
  '/en/lawyer/': dict(
    title='Attorney Zeng Taiping | Chengdu Tax Lawyer',
    desc='Attorney Zeng Taiping practices at SGLA LAW FIRM, Chengdu, with a multidisciplinary background in law, taxation and engineering. Qualified as a lawyer, tax accountant and patent agent, and a former practicing tax accountant at a 5A-rated tax accounting firm, he focuses on tax audits, tax disputes, tax-related criminal defense, invoice disputes, export tax refunds and corporate tax compliance. Call +86 139 0823 0232.',
    h1='Attorney Zeng Taiping: a tax lawyer with a background in law, taxation and engineering',
    frag='en/lawyer.html', og='hero-pen.webp', group='律师', lang='en'),
  '/en/referral/': dict(
    title='Co-Counsel Cooperation | Chengdu Tax Lawyer Zeng Taiping',
    desc='Chengdu tax lawyer Zeng Taiping accepts tax-related co-counsel matters from fellow lawyers, with clear case types, division of work, document handover and respect for the original representation. SGLA LAW FIRM. Call +86 139 0823 0232.',
    h1='Co-counsel cooperation: how tax audit, dispute and criminal cases are handled together',
    frag='en/referral.html', og='hero-pen.webp', group='合作', lang='en'),
  '/en/faq/': dict(
    title='Tax Legal Services FAQ | Audits, Disputes & Criminal Exposure',
    desc='Answers to common questions on tax audits, tax disputes, tax-related criminal exposure and engaging a lawyer — when to involve counsel, how matters are handled, the engagement process and key considerations. Chengdu tax lawyer Zeng Taiping.',
    h1='Tax Legal Services — Frequently Asked Questions',
    frag='en/faq.html', og='hero-pen.webp', group='问答', lang='en'),
  '/en/contact/': dict(
    title='Contact & Book a Consultation | Chengdu Tax Lawyer Zeng Taiping',
    desc='Contact Chengdu tax lawyer Zeng Taiping: +86 139 0823 0232, office in Jinniu District, Chengdu. Serving businesses and their actual controllers, shareholders and senior executives in Chengdu and Sichuan on tax law matters.',
    h1='Contact and appointment: start with what matters most right now',
    frag='en/contact.html', og='hero-pen.webp', group='联系', lang='en'),
  '/en/privacy/': dict(
    title='Privacy Policy | Chengdu Tax Lawyer Zeng Taiping',
    desc='How this website collects, uses and protects information submitted through the contact form, how anonymous analytics work, and how to contact the lawyer. SGLA Law Firm, Chengdu.',
    h1='Privacy Policy: how your information is used and protected',
    frag='en/privacy.html', og='hero-pen.webp', group='隐私', lang='en'),
}

# ---------------------------------------------------------------- FAQ 数据
SERVICE_FAQS = {
 '/tax-audit/': [
  ('收到《税务检查通知书》后，企业第一件事做什么？', '先核对文书载明的检查对象、所属期间、检查事项与要求提供资料的期限，并指定一个对外沟通窗口。在此之前不要仓促形成统一口径。可带上通知书、申报资料与核心合同先做初步沟通，具体时间要求以文书载明为准。'),
  ('税务稽查一般会查几年？', '先区分"检查涉及的所属年度"与"税款追征期限"：前者以检查通知载明的期间为准；后者按《税收征收管理法》第五十二条，因税务机关责任少缴的三年内可要求补缴且不加收滞纳金，因纳税人计算错误等失误少缴的一般追征三年、特殊情况延长至五年，偷税、抗税、骗税不受追征期限制。两者不能等同，适用时先核对文书范围与少缴原因。'),
  ('稽查期间企业可以自查补税吗？', '可以，但时点、范围与表述会影响后续定性与滞纳金计算。一般先核对所属期间与账面差异，再决定是否、如何提交自查说明；涉及可能被认定为偷税的情形，更应先固定交易事实后再行推进。'),
  ('股东或财务高管个人被调查，企业能一起处理吗？', '可以。个人所涉事项常与企业交易、内部审批或财务执行相关。我们会把企业资料与个人程序位置放在一起看，分别识别各自需要说明、保存和应对的问题，避免企业陈述与个人陈述相互矛盾。'),
  ('税务稽查应对大约需要准备哪些材料？', '通常需要通知书、检查所属期间的纳税申报表、账簿凭证、合同、发票、银行付款记录、内部审批文件及相关沟通记录。材料不齐也可以先说明所处阶段和期限，再按清单补充。'),
 ],
 '/tax-dispute/': [
  ('对税务处理决定不服，可以直接起诉吗？', '不可以。纳税争议须先依照决定缴纳税款及滞纳金或者提供相应担保，经税务机关确认后申请行政复议；对复议决定不服才能提起行政诉讼。这一前置程序依据《税收征收管理法》第八十八条。'),
  ('对税务罚款不服怎么办？', '对税务行政处罚决定不服，通常可以依法申请行政复议，也可以直接向人民法院提起行政诉讼；但税务机关当场作出的处罚决定属于复议前置情形，须先申请复议。是否当场作出，应查看文书载明内容。相关依据见《税收征收管理法》第八十八条、《行政复议法》第二十三条。'),
  ('税务行政复议和行政诉讼的期限是多久？', '一般情况下，申请行政复议应自知道或应当知道该行政行为之日起六十日内提出；不服复议决定的，自收到复议决定书之日起十五日内起诉；直接起诉的，通常自知道或应当知道作出行政行为之日起六个月内提出。起算时点因送达方式而异，应保存送达凭证。'),
  ('复议前置中“提供担保”如何操作？', '按《税收征收管理法》第八十八条及实施细则相关规定，纳税担保需经税务机关确认；担保形式、金额与确认程序以主管税务机关要求和文书载明内容为准。'),
  ('税务争议案件需要准备哪些证据？', '重点是能说明交易真实发生、计税依据如何形成以及程序是否合规的材料：合同、交付凭证、发票、付款记录、账簿、申报表、税务文书及送达凭证，以及此前与税务机关沟通的书面记录。'),
 ],
 '/tax-crime-defense/': [
  ('补缴税款后还会被追究刑事责任吗？', '《刑法》第二百零一条第四款规定，经税务机关依法下达追缴通知后补缴应纳税款、缴纳滞纳金、已受行政处罚的，不予追究刑事责任；但五年内因逃避缴纳税款受过刑事处罚或被税务机关给予二次以上行政处罚的除外。法释〔2024〕4号对立案前补缴期限作了进一步明确，需结合案件所处阶段适用。'),
  ('什么情况会构成虚开增值税专用发票罪？', '依据《刑法》第二百零五条及法释〔2024〕4号第十条，没有实际业务开票、有实际抵扣业务但超开、对不能抵扣业务虚构交易主体开票、篡改发票电子信息等，可能构成虚开；为虚增业绩、融资、贷款等不以骗抵税款为目的且未造成税款被骗损失的，不以本罪论处。认定时重点核对是否存在真实业务与骗抵税款目的。'),
  ('什么情况会构成骗取出口退税罪？', '依据《刑法》第二百零四条，使用虚开、非法购买或以其他非法手段取得的发票申报出口退税，将未负税或免税业务申报为已税业务，冒用他人出口业务，虚构出口业务品名、数量、单价，或以伪造、变造单据虚构出口事实等，属于法释〔2024〕4号第七条列举的“假报出口或者其他欺骗手段”。骗取国家出口退税款十万元以上为“数额较大”，五十万元以上、五百万元以上分别为“数额巨大”“数额特别巨大”（该解释第八条）。认定时以查实的退税款金额为准。'),
  ('财务负责人被公安经侦传唤，单位会一并被调查吗？', '可能。财务负责人是否承担个人责任，通常结合其是否参与决策、是否直接实施相关行为以及具体岗位权限判断；单位是否构成单位犯罪另需单独评价。应尽早固定岗位职责与审批流程材料。'),
  ('税务违法行为多久之后不再处罚？', '按《税收征收管理法》第八十六条，违反税收法律、行政法规应当给予行政处罚的行为，在五年内未被发现的，不再给予行政处罚；涉及偷税、抗税、骗税等情形的追征期限另有规定，两者应分别判断。'),
  ('刑事程序中企业还可以做合规整改吗？', '法释〔2024〕4号第二十一条规定，造成国家税款损失后补缴税款、挽回损失、有效合规整改的，可以从宽处罚；情节轻微不需要判处刑罚的，可以不起诉或免予刑事处罚。能否适用需结合案件阶段与整改证据判断。'),
 ],
 '/tax-compliance/': [
  ('什么是税务筹划的法律风险边界？', '税务安排应以真实交易为基础，与合同、发票、资金和交付相一致。风险通常出现在交易实质与票据不符、缺乏商业目的、政策适用条件不成立等环节，具体安排须逐项核对业务事实。'),
  ('股权转让中哪些税务问题容易被忽视？', '常见关注点包括计税依据如何确定、自然人股东与法人股东的差异、转让价格明显偏低时的核定、分期收款与交割安排，以及工商变更与纳税申报的先后顺序，需按转让主体与交易结构分别核对。'),
  ('企业被风险提示后，还能做合规体检吗？', '可以。风险提示阶段仍是梳理交易与票据流程、补齐内部证据、规范后续申报的窗口。体检产出通常是风险清单与整改顺序，而非对既往事项的结论性判断。'),
  ('技术成果入股能否递延纳税？', '符合条件的科技成果转化成果作价入股可适用递延纳税政策，但需满足主体、成果权属、备案等条件，且不属于本页一般性说明范围，建议就具体方案单独咨询。'),
  ('合规审查一般会产出什么？', '通常产出交易与票据流程图、风险点清单、法规依据对照表、整改优先级建议以及需要补充留存的证据目录。产出物不涉及对结果的承诺。'),
 ],
 '/cross-border-tax/': [
  ('非居民企业在中国取得收入，谁负责申报？', '一般区分非居民企业是否设立机构场所：未设立机构场所而取得来源于中国境内的所得，通常由支付人依法履行源泉扣缴义务；已设立机构场所的，按其实际联系所得申报，申报口径与税收协定待遇相关。'),
  ('跨境支付需要办理税务备案吗？', '境内机构向境外单笔支付达到一定金额的服务贸易款项等情形，通常需要办理税务备案并提交给银行；金额标准、适用项目与流程以现行规定为准。'),
  ('跨境交易资料应保存哪些？', '建议保存合同、发票或账单、付汇凭证、服务成果证明、转让定价相关资料以及备案回执，确保交易实质、定价依据与资金流向能够相互印证。'),
  ('常设机构风险如何识别？', '通常从境外人员在华停留时间、是否构成营业场所、是否以企业名义签订合同等方面判断，不同税收协定的口径存在差异，须按适用的协定逐项核对。'),
  ('关联交易需要准备什么？', '重点是关联关系说明、交易定价方法、可比性分析以及功能风险资产分析资料，用于说明定价是否符合独立交易原则，并按留存资料要求整理归档。'),
 ],
}

GLOBAL_FAQ = [
 # ---------- 一、税务稽查与检查 ----------
 ('稽查', '税务稽查一般会检查哪些内容？',
  '不少企业在收到检查通知时，最想知道的是"他们会查什么、查到什么程度"。税务检查通常围绕纳税申报的真实性展开，范围由检查通知书载明的事项与所属期间决定，并非无限扩大。了解大致范围，有助于判断需要准备哪些材料、哪些问题会成为重点。',
  '按照《税收征收管理法》第五十四条，税务机关有权检查账簿、记账凭证、报表及相关资料，检查纳税人电子信息系统，查询存款账户与纳税人的生产经营活动，并可责成提供相关资料。检查事项与期间一般在《税务检查通知书》中载明。',
  '检查范围因线索来源不同而各有侧重：例行检查多聚焦申报数据与账簿凭证是否一致；举报或风险线索指向的检查，往往集中在特定交易、特定年度或特定税种；涉及关联交易、私户收款或发票流向的，检查会延伸到资金流与业务流。超出通知书载明范围的检查要求，可以与检查人员核实依据。',
  '实务上建议先以通知书为边界建立材料清单：按所属期间整理申报表、账簿凭证、合同与付款记录，对检查关注的重点事项单独归集。发现口径不一致时，先核实事实再作说明，避免在材料未核对前形成相互矛盾的陈述。'),

 ('稽查', '收到《税务检查通知书》后，企业应当先做什么？',
  '收到通知书后，企业常见的第一反应是立刻配合、尽快把材料交上去。对案情简单、金额有限的检查，这样做通常没有问题。但如果涉及重大交易定性、较大补税金额或潜在刑事风险，抢在核对事实之前提交材料或形成口径，往往会压缩后续可用的应对空间。',
  '《税务检查通知书》通常会载明检查对象、所属期间、检查事项与要求提供资料的期限。按《税收征收管理法》第五十四条，企业有义务如实提供相关资料，不得拒绝、隐瞒。同时，纳税人依法享有陈述、申辩的权利。',
  '关键区别在于"配合"与"仓促回应"并不是一回事：按期提供真实材料是法定义务；但在事实尚未核对清楚时对交易性质作出定性表态、或签署与账簿不符的说明，则可能带来额外风险。金额较小、事实清楚的事项可以自行处理；涉及定性争议或金额较大的，宜先核对再回应。',
  '建议先确认文书真伪与载明事项，保存原始资料，指定一个对外沟通窗口统一口径，并按期限要求制定资料提交计划。带上通知书、申报资料与核心合同尽早做一次初步评估，有助于判断是否需要律师介入。'),

 ('稽查', '税务稽查期间，什么时候需要聘请律师介入？',
  '许多企业习惯等税务处理决定出来后再请律师，认为"到时候再救济也不迟"。对于事实清楚、金额有限的检查，这种安排通常可行。但当案件涉及重大交易定性、较大补税金额、跨年度复杂事项或潜在刑事风险时，等到处理决定作出再介入，最有价值的工作窗口往往已经过去。',
  '依据《税收征收管理法》第五十四条，检查阶段税务机关可以要求提供资料、询问并记录；《行政处罚法》第四十四条、第四十五条则要求在作出处罚决定前告知事实、理由与依据，并听取当事人的陈述申辩。这些程序环节为律师参与提供了明确空间。',
  '是否需要介入，可以按三点自我判断：一是补税金额是否可能达到较大规模；二是交易定性是否存在实质争议（如关联交易、股权转让、发票流向）；三是检查中是否已出现刑事风险信号（如私户收款、虚开线索）。三项中有其一，尽早介入的价值通常大于事后救济；反之，简单检查可先自行配合。',
  '建议在收到通知书后即做一次阶段性评估，明确当前程序位置、资料准备重点与可能的争议点。律师在检查阶段可以协助核对文书范围、梳理交易事实、参与沟通并准备陈述申辩材料；需要强调的是，这不改变企业如实提供资料的法定义务。'),

 ('稽查', '税务律师可以代理或陪同企业参与税务检查过程吗？',
  '企业常问"律师能不能替我们去跟税务人员沟通"。这里需要区分两类事情：客观事实的说明与材料的提供，通常由企业自身完成最准确；而程序权利的行使、法律意见的表达与争议口径的把关，则适合由律师参与。把两者的角色分清，配合会更顺畅。',
  '《税收征收管理法》第五十四条赋予税务机关检查权，纳税人应如实提供资料并享有陈述、申辩权。律师可以依据委托，协助企业核对检查范围、指导资料准备、参与沟通并出具法律意见；涉及听证的，《行政处罚法》第六十三条、第六十四条允许当事人要求听证并委托代理。',
  '需要明确的边界是：律师不能替代企业完成事实陈述——交易是否真实发生、款项如何流转，企业最清楚；对于检查人员要求提供的账簿、凭证等资料，企业应按规定如实提交，律师的作用在于确保提交范围与检查事项相对应、口径前后一致。若检查中发现涉嫌犯罪线索，程序性质会发生变化，届时企业层面与个人层面的应对需要分别评估。',
  '实务中较稳妥的做法是由企业指定一名熟悉业务的对接人，律师协助其梳理材料与口径，并在需要表达法律意见或行使程序权利时参与沟通。这样既不回避配合义务，也能避免因表述不当产生新的争议。'),

 # ---------- 二、税务争议与救济 ----------
 ('争议', '对税务处理决定不服，可以直接提起行政诉讼吗？',
  '拿到补税决定后，很多企业的第一反应是"直接去法院告"。但对税款本身有异议的案件，这个路径通常走不通——法律要求先经过行政复议这道程序。区分"对税款有异议"和"对处罚有异议"，是选择救济路径的第一步。',
  '《税收征收管理法》第八十八条第一款规定：纳税人、扣缴义务人、纳税担保人同税务机关在纳税上发生争议时，必须先依照税务机关的纳税决定缴纳或者解缴税款及滞纳金或者提供相应的担保，然后可以依法申请行政复议；对行政复议决定不服的，可以依法向人民法院起诉。',
  '这里的关键是"纳税争议"的范围，主要指税款征收、计税依据、税率适用等实体争议，这类案件必须先缴税或提供经确认的担保，再申请复议，对复议决定不服才能起诉。它适用于纳税争议；对处罚决定、强制执行措施或税收保全措施不服的，属于另一类争议，不适用这一前置要求（见下一题）。此外，缴税或担保是复议的门槛，不等于认可原决定。',
  '建议先确认文书性质究竟是《税务处理决定书》还是《税务行政处罚决定书》，再据此判断路径。若属纳税争议，应尽早规划缴税或担保安排——由于复议申请期限与缴清税款或担保确认的时点相关，资金或担保的筹措时间需要预留。'),

 ('争议', '对税务罚款不服，应当如何申请救济？',
  '与补税争议不同，企业对罚款决定不服时通常有更直接的选择：既可以申请行政复议，也可以直接向法院起诉，不需要先缴罚款。但存在一处法定例外——税务机关当场作出的行政处罚决定属于复议前置，须先申请复议。这一点常被忽略，值得单独说明。',
  '《税收征收管理法》第八十八条第二款规定：当事人对税务机关的处罚决定、强制执行措施或者税收保全措施不服的，可以依法申请行政复议，也可以依法向人民法院起诉。《行政复议法》第二十三条则将"对当场作出的行政处罚决定不服"列为复议前置情形；修订后的《税务行政复议规则》（国家税务总局令第 63 号）第三十八条第二项亦予明确。选择其中一种路径后，另一种路径的适用会受到程序规则限制。',
  '需要注意的是两条路径各有利弊：复议程序相对简便、周期较短，由上级税务机关审查，适合强调专业认定与程序瑕疵的案件；行政诉讼由法院审查，独立性更强，适合法律争议突出、需要司法判断的案件。选择时要考虑期限——直接起诉一般为六个月，申请复议一般为六十日，起算点以文书送达与告知情况确定，不可两误。罚款决定作出前若已告知听证权利，听证是处罚程序中的重要环节，与事后救济是两个阶段。',
  '建议收到处罚决定后先核对文书载明的救济方式与期限，再结合争议焦点选择路径。若同时涉及补税与罚款，两类决定的救济路径不同，需要分别规划、分别按期行动，避免用一种思路处理两份文书。'),

 ('争议', '税务行政复议和行政诉讼的期限如何计算？',
  '期限问题是税务争议中最容易造成不可逆后果的环节——错过期限，往往直接丧失救济机会。期限并非都从"收到文书之日"起算，不同程序、不同情形的起算点并不相同，这是最需要仔细核对的地方。',
  '依《行政复议法》（2023修订，2024年1月1日施行）第二十条，一般应自知道或应当知道行政行为之日起六十日内申请复议；该条还规定，行政机关作出行政行为时未告知复议权利、机关和期限的，申请期限自知道或应当知道上述事项之日起算，但自知道或应当知道行政行为内容之日起最长不超过一年。依《行政诉讼法》第四十六条，直接起诉一般应自知道或应当知道作出行政行为之日起六个月内提出；不服复议决定的，依《行政诉讼法》第四十五条，自收到复议决定书之日起十五日内起诉。',
  '税务案件还有一处特别规则：对征税行为（含税款、滞纳金）申请复议，须先按《税收征收管理法》第八十八条缴纳税款及滞纳金或提供经确认的担保，这一清税条件与一般行政复议的起算规则不同。现行《税务行政复议规则》（国家税务总局令第 21 号）第三十三条对起算另有规定；修订后的规则（国家税务总局令第 63 号）自 2027 年 1 月 1 日起施行，一般申请期限改由第三十四条规定，送达起算细化于第三十六条，征税行为的清税条件依第三十九条仍按《税收征收管理法》办理。不能仅因条文序号变化就认定清税条件取消。行政处罚追责期限（《税收征收管理法》第八十六条的五年）是另一套制度，与救济期限无关。',
  '建议把每份文书的送达日期、缴税或担保确认日期分别记录下来，据此推算各程序的期限，并预留材料准备时间。文书告知的期限与法律规定不一致，或对起算点有疑问时，应尽早以书面方式向作出机关确认，不要以口头答复替代核对。涉及 2027 年前后跨期行为的，应按行为发生时有效的规则判断。'),

 ('争议', '税务争议已经发生，什么时候委托律师比较合适？',
  '不少企业在争议初期选择自行沟通，希望"先试试看"，到复议或诉讼阶段再请律师。对于事实清楚、金额有限的事项，这样安排通常可行；但如果争议涉及交易定性、证据结构或程序瑕疵，等到进入正式程序再介入，证据与口径往往已经定型，调整空间会明显变小。',
  '税务争议的处理高度依赖程序节点：陈述申辩、听证、复议申请、缴税或担保安排、起诉期限，每一步都有相应要求。以《行政处罚法》为例，当事人要求听证的，应在告知后五日内提出——这类短期限决定了委托时点不能过晚。',
  '判断是否到了委托时点，可以看三点：一是争议金额是否已经具体到需要测算风险敞口；二是问题是否从"事实核对"转向"法律适用与程序选择"；三是是否已进入有明确期限的程序（如听证告知、复议期限起算）。当后两点出现时，委托的边际价值通常高于继续自行摸索；若仅是对某项申报口径的初步疑问，先内部核对往往更经济。',
  '建议带上税务文书、送达凭证、相关合同与账簿资料做一次阶段性评估，明确当前程序位置、可用期限与争议焦点。律师介入后可以先解决"路径选择与期限管理"这类不可逆事项，再逐步展开实体论证，避免把有限时间花在后期难以补救的问题上。'),

 # ---------- 三、涉税刑事风险 ----------
 ('刑事', '企业涉税违法，法定代表人和财务负责人会承担刑事责任吗？',
  '涉税案件一旦进入刑事程序，企业和相关人员最关心的是"会不会追到人"。答案不是简单的"会"或"不会"——它取决于罪名本身是否有单位犯罪形态，以及个人在决策和执行中的实际参与程度。把这两层分开看，判断会清晰很多。',
  '《刑法》第三十条规定公司、企业等单位实施的危害社会行为，法律规定为单位犯罪的，应当负刑事责任；第三十一条规定单位犯罪的，对单位判处罚金，并对其直接负责的主管人员和其他直接责任人员判处刑罚。第二百零五条虚开增值税专用发票罪包含单位犯罪形态；而逃税罪（第二百零一条）的刑事责任实务中多落在自然人身上。',
  '个人是否入责，关键在于是否为"直接负责的主管人员"或"其他直接责任人员"，通常结合是否参与决策、是否直接实施相关行为、岗位权限与获益情况判断，并非所有担任法定代表人或财务负责人职务的人都会被追责。名义挂职、未参与实际经营决策的人员与直接拍板、组织实施的人员，结论可能完全不同。',
  '企业与涉案个人在利益可能冲突时，可能需要分别委托律师——例如企业强调交易真实以减轻单位责任，而个人需要说明自己未参与决策，两者口径需要分别设计。建议尽早固定岗位职责、授权审批文件与实际参与程度的证据，避免把"职务身份"直接等同于"责任承担"。'),

 ('刑事', '企业补缴税款后，是否还可能被追究逃税罪的刑事责任？',
  '很多企业认为"把税补上就没事了"。这个判断在一定条件下成立，但并非绝对——补缴的时点、是否已完成行政处理、以及此前的违法记录，都会影响结论。更要注意的是，这套规则只适用于逃税罪，不适用于虚开或骗取出口退税。',
  '《刑法》第二百零一条第四款规定：有第一款行为，经税务机关依法下达追缴通知后，补缴应纳税款、缴纳滞纳金、已受行政处罚的，不予追究刑事责任；但是，五年内因逃避缴纳税款受过刑事处罚或者被税务机关给予二次以上行政处罚的除外。这是逃税罪特有的行政前置与免责机制。',
  '关键要区分四种情形：税务机关通知前主动补缴且系初次违法的，适用空间较大；税务机关下达追缴通知后按规定补缴税款、缴纳滞纳金并已受行政处罚的，依法不予追究刑事责任；已被公安机关立案后再补缴的，通常不能再适用这一行政免责机制，但仍可作为量刑情节；案件涉及虚开发票或骗取出口退税的，影响机制完全不同，不能套用逃税罪的分析框架。此外，五年内曾因逃避缴纳税款受刑事处罚或两次以上行政处罚的，属于法定除外情形。',
  '建议先确认案件所处阶段——是税务检查、行政处理还是已经立案，再判断补缴的时点与方式。补缴不仅是付款动作，还涉及追缴通知、滞纳金、行政处罚是否已完成等程序要件，宜在专业评估后推进，并完整保存缴款凭证与行政处理文书。'),

 ('刑事', '什么情况下可能构成虚开增值税专用发票罪？',
  '发票流向与真实业务对不上，是企业最紧张的情形之一。但需要明确：并非所有票据不一致都构成犯罪——是否以骗取税款为目的、是否造成国家税款损失，是区分罪与非罪的核心。这一点在近年司法解释中已经明确。',
  '《刑法》第二百零五条规定了虚开增值税专用发票罪。最高人民法院、最高人民检察院《关于办理危害税收征管刑事案件适用法律若干问题的解释》（法释〔2024〕4号）第十条列举了构成"虚开"的情形，包括没有实际业务开具发票、有实际业务但超开、以虚构主体开具、篡改发票电子信息等；同时明确，为虚增业绩、融资、贷款等目的开具，不以骗抵税款为目的且未因抵扣造成税款被骗损失的，不以本罪论处。',
  '适用上的关键在于两点：一是是否存在真实业务——有真实交易但票面金额、主体与实际不完全一致的，与完全无业务的虚构开票，性质不同；二是是否具有骗抵税款目的并造成税款损失。此外，此罪有单位犯罪形态，单位与直接责任人员可能同时被追究，与个人逃税案件的结构并不相同。',
  '建议先把合同、交付凭证、资金流水、发票与抵扣情况放在同一时间线上核对，识别不一致的具体环节。发现异常时，优先固定能够证明交易真实性的材料，并评估是否已产生抵扣与税款损失；不同环节对应不同的应对策略，笼统地"补票"或"冲红"未必能消除风险。'),

 ('刑事', '涉税刑事案件能否申请取保候审或不批准逮捕？',
  '一旦相关人员被刑事拘留，家属和企业最急迫的问题往往是"能不能先出来"。取保候审与不批准逮捕是两种不同程序，适用阶段和条件各异，但都不是自动获得——需要结合涉嫌罪名、可能判处的刑罚与社会危险性具体判断。',
  '《刑事诉讼法》第六十七条规定，可能判处管制、拘役或者独立适用附加刑的，可能判处有期徒刑以上刑罚但采取取保候审不致发生社会危险性的，患严重疾病、生活不能自理或怀孕哺乳自己婴儿的妇女且不致发生社会危险性的，以及羁押期限届满案件尚未办结的，可以取保候审。关于逮捕，第八十一条规定，人民检察院在审查批准逮捕时可以讯问犯罪嫌疑人、听取辩护律师意见；犯罪嫌疑人认罪认罚的，应当告知其诉讼权利。',
  '涉税案件在这两项程序上有其特点：一是案件多与资金、账册、书证等证据相关，证据固定程度影响社会危险性判断；二是补缴税款、挽回国家税款损失的情况，可能成为评估的因素之一；三是涉税犯罪非暴力性质明显，符合条件时申请空间相对存在。但能否获批取决于具体案情，不能承诺结果；处于侦查阶段的案件，律师可以提交不予批准逮捕的法律意见或取保候审申请。',
  '建议尽早委托律师会见，了解涉嫌罪名与案件阶段，再据此准备申请材料：包括固定居住与工作证明、家庭需要照护的情形、退缴税款或挽回损失的材料等。同时要避免企业与个人就事实作出相互矛盾的陈述，否则可能影响后续辩护空间。'),

 ('刑事', '财务负责人被公安机关传唤，企业和当事人应当如何应对？',
  '财务负责人被经侦传唤，企业和当事人往往的第一反应是慌乱，或急于"把事情说清楚"。但传唤的性质、涉嫌罪名与个人参与程度尚未明确时，仓促陈述容易留下前后不一的记录，反而增加后续说明难度。先弄清程序位置，再决定如何应对，是更稳妥的顺序。',
  '依据《刑事诉讼法》，公安机关可以依法对犯罪嫌疑人进行讯问、传唤；当事人有如实回答与辨认的权利义务，也有拒绝回答与本案无关问题的权利。单位是否构成单位犯罪另需单独评价——这取决于是否以单位名义实施、违法所得是否归单位等，并不因某个人被传唤就自动成立。',
  '个人层面与单位层面的关注点不同：个人要判断是否属于"直接负责的主管人员"或"其他直接责任人员"，关键在于是否参与决策、是否直接实施及岗位权限；单位则要梳理相关交易与票据流程、固定岗位职责与授权审批材料。若企业与涉案个人的利益出现分歧，可能需要分别委托律师，避免用一套口径处理两个层面的问题。',
  '建议先确认传唤文书的性质与涉嫌罪名，核实是否有拘留等强制措施；当事人接受询问时应就已知事实如实陈述，对不清楚的事项不作推测性回答。企业侧同步固定岗位职责与审批流程材料，梳理业务事实与票据流转，并尽快就是否需要律师介入作出决定。'),

 # ---------- 四、企业税务合规与筹划 ----------
 ('企业合规', '什么是税务筹划的法律风险边界？',
  '很多企业把"税务筹划"理解为找政策、套优惠，但真正决定风险高低的，是安排有没有真实交易支撑。筹划与偷税的界限，往往就落在交易实质、商业目的与票据资金是否一致上。',
  '税务安排应以真实交易为基础，与合同、发票、资金和交付相互印证。风险通常出现在交易实质与票据不符、缺乏合理商业目的、政策适用条件不成立等环节，判断时不能只看形式是否合规。',
  '相关依据散见于《税收征收管理法》及各类税收规范性文件，具体政策能否适用需逐项核对主体、交易与备案条件。本文为一般性说明，个案须结合业务事实核验，具体以现行有效法规为准，待律师审核。',
  '若交易结构较复杂或金额较大，建议在方案落地前做一次合规审查。深入阅读见律师专栏《税务筹划的法律风险边界在哪里？》；系统性判断可进入企业税务合规与筹划服务页。'),

 ('企业合规', '股权转让中哪些税务问题容易被忽视？',
  '股权转让看似只是签合同、办工商变更，但税务上的关注点集中在"价格是否合理、计税依据如何确定、何时申报"这几处，稍有疏忽就容易在交割后补税或被核定。',
  '常见关注点包括计税依据如何确定、自然人股东与法人股东的差异、转让价格明显偏低时的核定、分期收款与交割安排，以及工商变更与纳税申报的先后顺序，需按转让主体与交易结构分别核对。',
  '涉及计税依据与核定征收的规则以现行有效税收法规为准，价格是否明显偏低的判断亦需结合具体交易，具体以文书载明和法规为准，待律师审核。',
  '建议在签约前准备定价依据、净资产资料与作价说明。深入阅读见律师专栏《股权转让前的税务底稿：交易价格、计税依据与资料准备》。'),

 ('企业合规', '企业被风险提示后，还能做合规体检吗？',
  '收到税务机关风险提示后，不少企业以为"已经来不及了"。实际上，风险提示通常仍处于核查前的窗口期，此时主动梳理交易与票据，仍有机会控制风险范围。',
  '风险提示阶段仍是梳理交易与票据流程、补齐内部证据、规范后续申报的窗口。合规体检产出通常是风险清单与整改顺序，重点在于把事实固定下来，而非对既往事项作结论性判断。',
  '若在窗口期内补材料、改口径或删记录，反而可能加大后续风险。相关判断以现行有效法规与文书载明为准，待律师审核。',
  '建议先核对提示涉及的范围与所属期间，再有针对性地整理材料。深入阅读见律师专栏《从风险提示到立案检查：企业什么时候该启动税务应对预案》。'),

 ('企业合规', '技术成果入股能否递延纳税？',
  '以技术成果作价入股，符合条件时可以适用递延纳税，但"技术成果"的范围、权属、备案等都有条件，不能仅凭一纸评估就默认适用。',
  '符合条件的科技成果转化成果作价入股可适用递延纳税政策，但需满足主体、成果权属、备案等条件，且不属于本页一般性说明范围。判断时应先看成果权属是否清晰、是否属于政策列举范围。',
  '递延纳税属于税收规范性文件规定的优惠，适用条件与备案要求以现行有效规定为准，本条不构成对个案能否适用的判断，待律师审核。',
  '建议就具体成果、权属与交易结构单独咨询，并同步准备权属证明与作价依据。'),

 ('企业合规', '合规审查一般会产出什么？',
  '企业委托合规审查，最关心的是"能拿到什么"。合规审查的价值在于把散落的风险点系统梳理出来，并按优先级排序，而不是给出一句"没问题"的结论。',
  '通常产出交易与票据流程图、风险点清单、法规依据对照表、整改优先级建议以及需要补充留存的证据目录。产出物侧重风险识别与整改顺序，不涉及对结果的承诺。',
  '合规审查的定位是事前治理工具，不能替代税务机关的认定，也不对检查或稽查结果作保证。具体依据以现行有效法规为准，待律师审核。',
  '建议先明确审查范围与目标交易，再据产出清单逐项落实整改与证据留存。可进入企业税务合规与筹划服务页了解办理步骤。'),

 # ---------- 五、跨境税务 ----------
 ('跨境税务', '非居民企业在中国取得收入，谁负责申报？',
  '涉外交易中，"谁来申报"取决于境外主体在中国有没有设立机构、场所。主体不同，申报义务和扣缴责任的分配也不同。',
  '一般区分非居民企业是否设立机构场所：未设立机构场所而取得来源于中国境内的所得，通常由支付人依法履行源泉扣缴义务；已设立机构场所的，按其实际联系所得申报，申报口径与税收协定待遇相关。',
  '源泉扣缴与协定待遇的适用以《企业所得税法》及相关规范性文件、适用税收协定为准，具体判断以交易事实与文书载明内容为准，待律师审核。',
  '建议先确认境外主体是否构成机构场所、所得来源地及适用协定，再确定申报或扣缴路径。服务页已梳理跨境支付的备案义务，可作进一步参考。'),

 ('跨境税务', '跨境支付需要办理税务备案吗？',
  '向境外付款前，企业常问"要不要先做税务备案"。是否备案取决于付款性质与单笔金额是否达到标准，通常需要先判断再向银行提交。',
  '境内机构向境外单笔支付达到一定金额的服务贸易款项等情形，通常需要办理税务备案并提交给银行；金额标准、适用项目与流程以现行规定为准。未见豁免情形的，不能仅凭合同金额自行判断。',
  '备案标准、适用项目与流程以现行有效规定为准，本条为一般性说明，个案是否触发备案须结合付款项目与金额判断，待律师审核。',
  '建议先按合同核对付款项目与金额，再据现行标准判断是否备案并准备材料。深入阅读见律师专栏《跨境支付需要办理税务备案吗？金额标准是多少？》。'),

 ('跨境税务', '关联交易需要准备什么？',
  '跨境关联交易被重点关注的是"定价是否公允"。企业要证明定价符合独立交易原则，靠的不是一句说明，而是成体系的资料。',
  '重点是关联关系说明、交易定价方法、可比性分析以及功能风险资产分析资料，用于说明定价是否符合独立交易原则，并按留存资料要求整理归档。',
  '同期资料与留存要求依据《企业所得税法》及其实施办法、特别纳税调整相关规范性文件，具体门槛与内容以现行有效规定为准，待律师审核。',
  '建议按关联关系、功能风险、定价方法、可比性分析四条线归集资料，并注意资料形成时间。深入阅读见律师专栏《关联交易要准备哪些转让定价资料？》。'),

 ('跨境税务', '常设机构风险如何识别？',
  '境外人员长期在华工作，是否让境外企业在中国形成常设机构，是跨境税务里的高频争议点。判断要看停留时间、场所与签约权，还要看适用协定的具体口径。',
  '通常从境外人员在华停留时间、是否构成营业场所、是否以企业名义签订合同等方面判断，不同税收协定的口径存在差异，须按适用的协定逐项核对。',
  '常设机构的判定以适用税收协定与国内法为准，协定间条款不同，结论也会不同，本条不替代个案分析，具体以现行有效规定为准，待律师审核。',
  '建议先梳理境外人员在华行程与工作权限，再对照适用协定判断。可进入跨境税务服务页了解资料准备清单。'),

 ('跨境税务', '跨境交易资料应保存哪些？',
  '跨境交易的事后核查，往往取决于企业能否拿出完整资料证明交易真实、定价合理、资金清晰。资料留存不是形式要求，而是应对核查的基础。',
  '建议保存合同、发票或账单、付汇凭证、服务成果证明、转让定价相关资料以及备案回执，确保交易实质、定价依据与资金流向能够相互印证。',
  '资料留存期限与内容要求以现行有效税收法规及规范性文件为准，具体保存范围须结合交易类型判断，待律师审核。',
  '建议建立按交易归集的留存目录，标注资料形成时间与对应关系。深入阅读见律师专栏《跨境支付税务备案：合同、发票与申报材料怎么对上？》。'),

 # ---------- 六、律师委托与合作 ----------
 ('合作方式', '税务律师与注册税务师（税务师）有什么区别？',
  '企业在选择专业人士时，容易把"税务律师"和"税务师"混为一谈——两者都处理税务问题，但专业训练、执业依据与工作重点不同。了解区别，有助于判断当前问题更适合由谁来解决，或者是否需要两者协作。',
  '税务律师是依法取得律师执业证书、以律师身份执业的专业人员，执业受《律师法》规范，工作重心在法律适用、程序权利、争议解决与刑事辩护；税务师是通过税务师职业资格考试并依法执业的专业人员，工作重心在税务申报、涉税鉴证、税务咨询与筹划等财税专业领域。曾太平律师同时具有律师与税务师资格，可在两类视角下协同处理问题。',
  '分工上的典型区别是：申报准确性、税额计算、鉴证报告等事项，通常由税务师事务所承担更为常见；而涉及法律定性、行政复议与诉讼、听证程序、涉税刑事风险与证据规则的事项，属于律师的核心工作范围。案件往往跨越两者——比如补税金额的计算需要财税核对，而救济路径的选择与期限管理则由律师把关。',
  '建议按问题性质判断：如果是申报或核算层面的疑问，税务师可以高效解决；如果涉及"是否构成偷税""该走复议还是诉讼""是否触及刑事风险"这类法律判断，建议由税务律师评估。复杂案件中，律师与税务师协作往往比单一视角更有效。'),

 ('合作方式', '税务律师的服务费用如何确定？',
  '委托前最实际的问题之一便是费用。税务案件在金额、复杂程度与程序阶段上差异很大，因此收费通常不是统一定价，而是根据案件具体情况与服务范围协商确定，并在委托合同中明确约定。',
  '律师服务收费一般综合案件类型、争议金额、工作内容、复杂程度、耗时与所处程序阶段等因素确定。税务合规审查、专项法律顾问与法律咨询等服务，可按服务范围与工作量约定固定费用；税务行政复议、行政诉讼与涉税刑事辩护等服务，则结合案件复杂程度与程序阶段确定。具体计费方式与费用范围以委托合同约定为准。',
  '需要明确的边界是：本页不对案件结果作出承诺，收费也不与案件结果直接挂钩作出保证。交谈阶段可以先说明案件所处环节与核心争议，据此判断工作范围——是阶段性评估、专项法律意见，还是覆盖多个程序的全程服务。范围不同，费用结构自然不同；在范围未明确前比较报价，意义有限。',
  '建议在首次沟通时准备好税务文书、所处阶段与大致争议金额，以便对工作内容作出具体评估。费用条款、服务范围、双方权利义务均以书面委托合同为准，沟通阶段可以先就工作范围达成一致，再讨论费用安排。'),

 ('合作方式', '税务案件能否只委托律师处理其中某一个环节？',
  '不少企业并不打算把整个案件全程委托出去，而是希望"只做这一段"——比如只评估是否应复议、只参与听证、或只处理取保候审申请。这种分阶段委托在实践中是可行的，关键是事先把阶段边界写清楚。',
  '律师服务范围由委托合同约定，可以针对特定事项或特定程序阶段提供法律服务，例如阶段性法律评估、听证代理、复议或诉讼代理、刑事程序中的会见与取保候审申请等。每个阶段的工作内容、交付成果与费用应分别明确。',
  '分阶段委托的边界在于：阶段性服务只覆盖约定事项，不自动延伸到其他程序。例如完成听证代理后，若进入复议或诉讼，需要另行确认是否继续委托；刑事程序中，侦查、审查起诉与审判阶段通常也需要分别约定。此外，不同阶段之间存在信息与策略衔接，若后续更换或增加受托律师，需要注意材料交接与口径一致。',
  '建议先明确当前最需要解决的具体问题，据此确定委托范围——把"先做一次评估"和"全程代理"区分开来，有助于控制成本。阶段性工作完成后，再根据案件进展决定是否进入下一阶段，避免一次性约定超出实际需要的服务范围。'),

 ('合作方式', '企业已经聘请会计师事务所或税务师事务所，还需要税务律师吗？',
  '很多企业已有长期合作的会计师或税务师团队，因此在考虑律师时会问"是不是重复了"。事实上，两类专业人员在税务事务中承担的角色并不相同——是否需要律师，取决于问题是否进入法律判断与程序争议层面。',
  '会计师事务所、税务师事务所的工作重点在财务核算、纳税申报、涉税鉴证与税务筹划等财税专业事项；税务律师的工作重点在法律适用、程序权利、争议解决与刑事辩护。曾太平律师同时具有律师与税务师资格，能够在两类视角之间衔接，但律师的业务范围仍以法律服务为限。',
  '判断是否需要律师，可以看问题性质：如果争议停留在"税额如何计算、申报如何更正"层面，现有财税顾问团队通常可以处理；当问题转向"是否构成偷税、救济路径如何选择、听证与复议期限如何把握、是否触及刑事风险"时，就进入了律师的专业范围。有时还需要两类机构协作——由税务师核对税额与账目，由律师处理法律定性与程序。',
  '建议在出现法律定性争议、收到处罚或处理文书、或发现刑事风险信号时，安排一次独立的法律评估。已有财税顾问并不意味着多余：相反，把事实与数据准备交由熟悉的财税团队，把法律判断交由律师，往往分工更清晰、成本更有效。'),

 ('合作方式', '委托律师后，企业提供的资料和商业信息如何保密？',
  '企业在委托前常有顾虑：把账册、合同、交易安排交给律师，信息是否安全。这种顾虑是合理的——涉税材料往往包含企业经营的核心信息，保密既是律师的职业义务，也应在委托关系中落实为具体安排。',
  '《律师法》第三十八条规定，律师应当保守在执业活动中知悉的国家秘密、商业秘密，不得泄露当事人的隐私。依照律师执业规范，律师对执业中知悉的委托人有关情况和信息负有保密义务，该义务不因委托关系结束而终止，法律规定应当披露的情形除外。',
  '需要区分的是：律师的保密义务覆盖执业中知悉的委托人信息，但具体保密范围、资料使用方式与返还或销毁安排，仍应在委托合同中明确。沟通阶段建议先提供阶段性材料与事实说明，避免在委托关系成立前提交完整账册或敏感个人信息；涉密程度较高的资料，可约定专人保管、限定使用范围与传递方式。',
  '建议在委托合同中写明保密条款与资料处理方式，交接材料时制作清单并约定返还或留存期限。对于特别敏感的商业模式或客户信息，可以在沟通初期说明保密要求，由律师据此安排相应的资料接收与保管流程。'),

 ('合作方式', '成都以外的企业或外地案件可以委托办理吗？',
  '外地企业常担心"成都在地律师能不能办我们这里的案子"。地理距离本身通常不是障碍——税务法律事务大量依赖书面材料与程序节点，是否适合委托，更多取决于案件管辖、程序阶段与资料调取方式。',
  '律师执业不受地域限制，可以接受异地当事人的委托。税务案件中，复议、诉讼与刑事程序各有管辖规则，需要按具体机关与文书确定；材料交接、现场沟通与出庭安排，则依案件阶段分别处理。',
  '按案件类型看，合规审查、法律意见出具、复议与诉讼材料准备等工作，主要依靠书面材料完成，异地办理通常不存在实质障碍；需要现场配合的事项，如检查阶段的沟通、听证、开庭会见等，则需结合地点与时间安排具体方案。是否适合异地委托，取决于案件对现场工作的依赖程度，而非企业所在地。',
  '建议先说明企业所在地、文书载明的机关与当前程序阶段，据此评估哪些工作可以远程完成、哪些需要现场安排。异地案件更应重视材料交接清单与沟通节点的约定，确保期限管理不因距离而延误。'),
]


# 规范化：将 (group, question, p1, p2, p3, p4) 合并为 (group, question, answer)，
# 四段之间用 </p><p> 连接，配合 build.py 的 <p>%s</p> 渲染为四个段落。
def _normalize(rows):
    out = []
    for r in rows:
        if len(r) == 6:
            g, q, *paras = r
            out.append((g, q, '</p><p>'.join(paras)))
        else:
            out.append(r)
    return out

GLOBAL_FAQ = _normalize(GLOBAL_FAQ)

# ---------------------------------------------------------------- 英文版 FAQ 数据
# ---------------------------------------------------------------- 英文版 FAQ 数据
EN_SERVICE_FAQS = {
 '/en/tax-audit/': [
  ('After receiving a Tax Inspection Notice, what should a business do first?', 'Check the scope of the examination, the period involved, the matters examined and the deadline for providing documents as stated in the notice, and designate a single communication channel. Do not rush into a unified position beforehand. You can start with the notice, the filings and the key contracts; the specific time requirements are governed by what the document states.'),
  ('How many years does a tax audit usually cover?', 'Under Article 52 of the Law on the Administration of Tax Collection, where tax was underpaid due to the tax authority\'s responsibility, it may be recovered within three years without a late payment surcharge; where it was underpaid due to a taxpayer\'s calculation error or similar mistake, the general recovery period is three years, extended to five in special cases; tax evasion, refusal to pay tax and tax fraud are not subject to these limits. Establish the reason the tax was underpaid first.'),
  ('Can a company make a voluntary self-correction payment during an audit?', 'Yes, but the timing, scope and wording affect how the matter is characterized and how the late payment surcharge is calculated. Generally, check the period and the differences in the books first, then decide whether and how to submit a self-check statement; where tax evasion may be found, fix the transaction facts before proceeding.'),
  ('If a shareholder or finance leader is investigated personally, can the company handle it together?', 'Yes. Matters involving individuals are often linked to company transactions, internal approvals or financial execution. We look at the company\'s records and the individual\'s procedural position together, identify separately what each needs to explain, preserve and respond to, and avoid contradictory statements.'),
  ('What materials are generally needed for a tax audit response?', 'Typically the notice, tax returns for the period under examination, ledgers and vouchers, contracts, invoices, bank payment records, internal approval documents and relevant communications. If materials are incomplete, you can first explain the stage and deadline and then add items against a list.'),
 ],
 '/en/tax-dispute/': [
  ('Can I sue directly if I disagree with a tax assessment?', 'No. In a tax payment dispute you must first pay the tax and late payment surcharge or provide corresponding security, obtain the tax authority\'s confirmation and apply for administrative reconsideration; only if you disagree with the reconsideration decision may you bring an administrative lawsuit. This prerequisite is based on Article 88 of the Law on the Administration of Tax Collection.'),
  ('What can I do if I disagree with a tax penalty?', 'For an administrative penalty decision you may apply for administrative reconsideration or bring an administrative lawsuit directly in court; unlike tax payment disputes, penalty disputes do not require reconsideration first. The deadline is as stated in the document; see Article 88 of the Law on the Administration of Tax Collection.'),
  ('What are the deadlines for reconsideration and litigation?', 'Generally, an application for administrative reconsideration must be made within 60 days from the date you became aware of the administrative act; a lawsuit after disagreeing with a reconsideration decision must generally be brought within 15 days of receiving that decision; a direct lawsuit is generally within six months from the date you knew or should have known of the act. The starting point depends on when the document was served.'),
  ('How does "providing security" work in the reconsideration prerequisite?', 'Under Article 88 of the Law on the Administration of Tax Collection and its implementing rules, tax security must be confirmed by the tax authority; the form, amount and confirmation procedure follow the requirements of the competent authority and what the document states.'),
  ('What evidence is needed in a tax dispute?', 'Chiefly materials showing that the transaction actually occurred, how the tax base was formed and whether procedure was followed: contracts, delivery records, invoices, payment records, books, returns, tax documents and proof of service, as well as prior written communications with the tax authority.'),
 ],
 '/en/tax-crime-defense/': [
  ('Can criminal liability still arise after paying the tax?', 'Article 201(4) of the Criminal Law provides that after a tax authority issues a recovery notice, full payment of the tax, the late payment surcharge and any administrative penalty means no criminal liability is pursued; except where the person received a criminal penalty or two or more administrative penalties for tax evasion within five years. Judicial Interpretation No. 4 (2024) further clarifies the pre-filing payment period, applied in light of the stage of the case.'),
  ('What constitutes the offence of falsifying special VAT invoices?', 'Under Article 205 of the Criminal Law and Article 10 of Judicial Interpretation No. 4 (2024), invoicing without an actual transaction, invoicing above the actual creditable amount, invoicing through a fabricated counterparty, or altering invoice electronic data may constitute the offence; invoicing to inflate performance, obtain financing or secure loans without intent to fraudulently claim tax credits and without causing tax loss is not punished under this offence. The focus is on whether there was a real transaction and an intent to fraudulently claim tax credits.'),
  ('What constitutes the offence of fraudulent export tax refunds?', 'Under Article 204 of the Criminal Law and Article 7 of Judicial Interpretation No. 4 (2024), false declarations or other fraudulent means include using illegally obtained invoices to claim refunds, declaring untaxed business as taxed, using another party\'s export business, fabricating export details, or using forged documents to invent export facts. A refund of RMB 100,000 or more is "relatively large"; RMB 500,000 and RMB 5,000,000 are "large" and "especially large" (Article 8), based on the verified amount.'),
  ('If a finance leader is summoned by police, will the company be investigated too?', 'Possibly. Whether the finance leader bears personal responsibility is generally assessed by whether they took part in decisions, directly carried out the conduct, and their role and authority; whether the company constitutes a corporate crime is assessed separately. Job descriptions and approval records should be preserved early.'),
  ('After how long can a tax violation no longer be penalized?', 'Under Article 86 of the Law on the Administration of Tax Collection, a violation of tax laws or regulations that is not discovered within five years is no longer subject to administrative penalty; limitation periods for recovering tax in cases of tax evasion, refusal to pay tax and tax fraud are separate and should be assessed independently.'),
  ('Can a company carry out compliance remediation during criminal proceedings?', 'Article 21 of Judicial Interpretation No. 4 (2024) provides that paying the tax after loss was caused, recovering the loss and carrying out effective compliance remediation may justify leniency; in minor cases not requiring punishment, prosecution may be declined or punishment exempted. Whether it applies depends on the case stage and evidence of remediation.'),
 ],
 '/en/tax-compliance/': [
  ('Where is the legal boundary for tax planning?', 'Tax arrangements should rest on real transactions and be consistent with contracts, invoices, funds and delivery. Risk typically arises where the substance does not match the paperwork, there is no commercial purpose, or the conditions for a policy do not apply; each arrangement must be checked against the business facts.'),
  ('Which tax issues in a share transfer are often overlooked?', 'Common points include how the tax base is determined, differences between individual and corporate shareholders, assessment where the price is clearly low, instalment payment and closing arrangements, and the order of company registration change and tax filing; these must be checked by reference to the transferor and the deal structure.'),
  ('After a risk alert, can a company still do a compliance check?', 'Yes. The risk-alert stage is still a window for reviewing transaction and invoice processes, completing internal evidence and regularizing later filings. The output is usually a risk list and a remediation order, not a conclusive judgment on past matters.'),
  ('Can equity contributed in technology qualify for tax deferral?', 'Where the conditions are met, deferred tax treatment may apply to qualifying technology commercialization contributed as equity, subject to the entity, ownership of the technology and filing requirements; it falls outside the general scope of this page, so seek advice on the specific plan.'),
  ('What does a compliance review typically produce?', 'Usually a map of transaction and invoice flows, a list of risk points, a table of applicable rules, recommended remediation priorities and a list of evidence to retain. The output involves no promise as to outcome.'),
 ],
 '/en/cross-border-tax/': [
  ('Who files for income earned in China by a non-resident enterprise?', 'Generally, distinguish whether the non-resident enterprise has a place of business in China: where it has no place of business and earns income sourced in China, the payer normally fulfils withholding obligations; where it has a place of business, income effectively connected with it is reported, and the reporting position relates to treaty benefits.'),
  ('Is tax recordation required for cross-border payments?', 'Where a domestic institution makes a single payment abroad reaching a threshold for trade in services and similar items, tax recordation is generally required and provided to the bank; thresholds, covered items and procedures follow the rules in force.'),
  ('What records should be kept for cross-border transactions?', 'It is advisable to keep contracts, invoices or statements, foreign exchange payment records, proof of services, transfer pricing materials and recordation receipts, so that the transaction substance, pricing basis and flow of funds corroborate one another.'),
  ('How is permanent establishment risk identified?', 'Usually by the duration of the overseas individual\'s stay in China, whether a place of business exists, and whether contracts are concluded in the enterprise\'s name; treaty positions differ and must be checked item by item under the applicable treaty.'),
  ('What is needed for related-party transactions?', 'Chiefly an explanation of the relationship, pricing methods, comparability analysis and functional, risk and asset analyses, showing that pricing follows the arm\'s length principle, organized and retained in line with documentation requirements.'),
 ],
}

EN_GLOBAL_FAQ = [
 # ---------- 1. Tax audits and inspections ----------
 ('audit', 'What does a tax audit usually examine?',
  'When an inspection notice arrives, the first question is often how far the tax authority will go. In practice an audit centres on the accuracy of tax returns, and its scope is defined by the matters and period stated in the notice rather than being open-ended. Knowing the rough boundaries helps you decide what to prepare and which issues are likely to matter.',
  'Under Article 54 of the Law on the Administration of Tax Collection, the tax authority may inspect books, vouchers, statements and related materials, examine electronic systems, inquire about bank accounts and business operations, and require relevant documents to be provided. The subject matter and period are generally stated in the Tax Inspection Notice.',
  'Scope varies with the source of the case: routine checks often focus on consistency between filed returns and accounting records; checks triggered by a tip-off or risk signal concentrate on particular transactions, years or taxes; and where related-party dealings, private-account receipts or invoice flows are involved, the review extends to the movement of funds and goods. Requirements beyond the stated scope can be clarified with the inspecting officers.',
  'Build a document checklist around the notice: organise returns, books, vouchers, contracts and payment records by period, and group materials specific to the issues under review. Where accounts do not agree, verify the facts before explaining them, so that later statements do not contradict one another.'),

 ('audit', 'What should a company do first after receiving a Tax Inspection Notice?',
  'The common first reaction is to cooperate immediately and hand over documents as quickly as possible. For a straightforward, low-value inspection that is usually fine. But where a major transaction characterisation, a large potential assessment or criminal exposure is involved, submitting materials or stating a position before the facts are checked can narrow the options available later.',
  'A Tax Inspection Notice usually states the subject, the period covered, the matters to be examined and the deadline for providing documents. Under Article 54 of the Law on the Administration of Tax Collection, the company must provide truthful materials and may not refuse or conceal them; at the same time it retains the right to make representations and defences.',
  'Cooperation and a rushed response are not the same thing. Providing truthful materials on time is a legal duty; but characterising a transaction or signing a statement that conflicts with the books before the facts are verified can create additional risk. Small, clear matters can often be handled in-house; where characterisation is disputed or amounts are significant, an early review is usually worthwhile.',
  'Verify that the document is genuine and note what it states, preserve original materials, appoint a single point of contact for all external communication, and plan document production against the stated deadline. Bringing the notice, filed returns and key contracts to an initial assessment helps determine whether a lawyer should be involved.'),

 ('audit', 'When should a lawyer be brought into a tax audit?',
  'Many companies wait until a tax assessment is issued before instructing a lawyer, assuming that a challenge can be mounted later. For clear, low-value inspections that can work. But where a major transaction characterisation, a large assessment, a complex multi-year matter or potential criminal exposure is involved, waiting until the decision is made often means the most valuable window has already closed.',
  'During an audit the tax authority may require documents and record statements under Article 54 of the Law on the Administration of Tax Collection. Articles 44 and 45 of the Administrative Penalty Law require that, before a penalty is imposed, the facts, reasons and basis be communicated and the party heard. These stages provide clear room for lawyer involvement.',
  'Three questions help judge the timing: could the assessment reach a significant size; is there a genuine dispute about how a transaction should be characterised (related-party dealings, share transfers, invoice flows); and have there been signals of criminal exposure (private-account receipts, falsified-invoice leads). If any applies, early involvement is usually worth more than a later challenge; if none applies, handling it internally first may be more economical.',
  'Arrange a stage assessment on receipt of the notice to fix the current procedural position, the documents to prepare and the likely points of dispute. A lawyer can help check the stated scope, organise the facts, take part in communications and prepare representations or defence materials. This does not change the company\'s duty to provide truthful materials.'),

 ('audit', 'Can a lawyer act for or accompany a company during a tax inspection?',
  'Companies often ask whether a lawyer can speak to the tax officers on their behalf. Two kinds of work need to be separated: explaining facts and producing documents are usually done most accurately by the company itself; exercising procedural rights, expressing legal positions and checking the consistency of a position are where a lawyer adds value. Keeping the roles distinct makes cooperation smoother.',
  'Article 54 of the Law on the Administration of Tax Collection gives the tax authority inspection powers, while the taxpayer must provide truthful materials and has rights of representation and defence. Acting under instruction, a lawyer can help check the inspection scope, guide document preparation, take part in communications and give legal opinions; where a hearing is involved, Articles 63 and 64 of the Administrative Penalty Law allow a party to request a hearing and be represented.',
  'The boundary matters: a lawyer cannot replace the company in stating what actually happened — whether a transaction occurred and how funds moved is something the company knows best. Required books and vouchers must be submitted as prescribed; the lawyer\'s role is to ensure that what is produced corresponds to the stated scope and that positions remain consistent. If a possible criminal lead emerges, the nature of the process changes and company-level and individual-level responses need separate assessment.',
  'A workable approach is for the company to designate one knowledgeable contact, with the lawyer helping organise materials and positions and joining communications where a legal view or a procedural right is at issue. This meets the duty to cooperate while reducing the risk of an inconsistent statement.'),

 # ---------- 2. Tax disputes and remedies ----------
 ('dispute', 'Can I bring an administrative lawsuit directly if I disagree with a tax assessment?',
  'On receiving an assessment, many companies think of going straight to court. For disputes about the tax itself, that route is generally not available: the law requires administrative reconsideration first. Distinguishing a dispute about tax from one about a penalty is the first step in choosing the right path.',
  'Article 88(1) of the Law on the Administration of Tax Collection provides that where a taxpayer, withholding agent or tax guarantor disputes a matter of tax payment with the tax authority, it must first pay or remit the tax and late-payment surcharge, or provide security, and may then apply for administrative reconsideration; only if dissatisfied with the reconsideration decision may it bring an administrative lawsuit.',
  'The key is the meaning of "tax payment dispute" — essentially disputes over tax collection, the tax base or rate application. These require payment or confirmed security before reconsideration, and a lawsuit only after the reconsideration decision. This prerequisite applies to tax payment disputes; challenges to a penalty decision, enforced execution or tax preservation measures fall into a different category and do not require prior reconsideration (see the next question). Paying or securing the tax is a gateway to reconsideration, not an acceptance of the original decision.',
  'First confirm whether the document is a Tax Disposition Decision or a Tax Administrative Penalty Decision, then determine the route. For a tax payment dispute, plan the payment or security arrangement early — because the reconsideration period is linked to the point when tax and surcharges are paid or security is confirmed, time needed to arrange funds or security must be built in.'),

 ('dispute', 'How should I challenge a tax penalty?',
  'Unlike a dispute over tax itself, a company that disagrees with a penalty has a more direct route: it may apply for administrative reconsideration or bring an administrative lawsuit, without first paying the penalty and without a reconsideration prerequisite. This is often confused with tax assessment disputes and is worth stating separately.',
  'Article 88(2) of the Law on the Administration of Tax Collection provides that a party dissatisfied with a penalty decision, enforced execution measure or tax preservation measure may apply for administrative reconsideration or bring an administrative lawsuit. Once one route is chosen, the rules on the other route may be affected.',
  'Each route has trade-offs. Reconsideration is relatively streamlined and faster, reviewed by the higher tax authority, and suits cases about specialised findings or procedural defects. A lawsuit is heard by a court and offers greater independence, suiting cases where the legal issue dominates. Deadlines differ: a direct lawsuit is generally six months and reconsideration generally sixty days, with the start point depending on service and notice of the document. A hearing, if requested before the penalty decision, is a distinct stage from a later challenge.',
  'Check the remedies and deadlines stated in the decision, then choose the route in light of the points in dispute. Where both an assessment and a penalty are involved, the two decisions follow different routes and must be planned and actioned separately — do not apply one approach to two documents.'),

 ('dispute', 'How are the deadlines for reconsideration and administrative litigation calculated?',
  'Deadlines are where tax disputes most often become irreversibly damaged — miss one and the remedy is usually lost. Not all periods run from the date a document is received; start points differ by procedure and by circumstance, and this is what needs the closest checking.',
  'Under Article 20 of the Administrative Reconsideration Law (revised 2023, effective 1 January 2024), an application is generally due within sixty days from when the party knew or should have known of the act. The same article provides that where the authority did not notify the party of the right to reconsideration, the competent body or the time limit, the period runs from when the party knew or should have known those matters, but no longer than one year from when it knew or should have known of the act. Under Article 46 of the Administrative Litigation Law, a direct lawsuit is generally within six months from when the party knew or should have known of the act; under Article 45, a suit after an unfavourable reconsideration decision is within fifteen days of receipt of that decision.',
  'Tax cases have an additional rule: under Article 33 of the Rules on Tax Administrative Reconsideration, the period for a tax payment dispute runs from the date the tax and surcharges are paid in full or security is provided and confirmed — not from the date the party became aware of the act. This differs from the general start point and is easy to overlook. The limitation on administrative penalties (five years under Article 86 of the Law on the Administration of Tax Collection) is a separate regime and must not be confused with remedy deadlines.',
  'Record the service date of each document and the date tax or security was confirmed, and calculate each period from the correct point, allowing time to prepare materials. If a stated deadline conflicts with the law, or the start point is unclear, confirm in writing with the issuing authority as early as possible rather than relying on a verbal reply.'),

 ('dispute', 'When is the right time to instruct a lawyer in a tax dispute?',
  'Many companies try to resolve a dispute in-house at first and only instruct a lawyer at the reconsideration or litigation stage. For clear, low-value matters that may be reasonable. But where the dispute turns on transaction characterisation, the structure of evidence or procedural defects, waiting until formal proceedings begin often means the evidence and positions have already hardened and the room to adjust is much smaller.',
  'Tax disputes turn on procedural milestones: representations, hearings, reconsideration applications, payment or security arrangements and limitation periods. Under the Administrative Penalty Law, a request for a hearing must be made within five days of notification — a short window that itself determines when instruction cannot be delayed.',
  'Consider three indicators: whether the amount in dispute is large enough to require a quantified risk assessment; whether the question has moved from fact-checking to legal characterisation and procedural choice; and whether a procedurally time-bound stage has begun (a hearing notice, or the start of a reconsideration period). When the latter two appear, the value of instructing a lawyer typically exceeds continuing alone; a preliminary question about a filing position can often be checked internally first.',
  'Bring the tax documents, proof of service, relevant contracts and books to a stage assessment to fix the current position, available deadlines and points in dispute. A lawyer can first resolve irreversible matters — route selection and deadline management — before developing the substantive argument, avoiding time spent on issues that cannot later be remedied.'),

 # ---------- 3. Tax-related criminal exposure ----------
 ('crime', 'Can a legal representative or finance leader bear criminal liability for a company\'s tax violation?',
  'Once a tax case enters the criminal process, the urgent question is whether individuals will be pursued. The answer is not a simple yes or no: it depends on whether the offence has a corporate form and on the individual\'s actual involvement in decisions and implementation. Separating those two layers makes the analysis much clearer.',
  'Article 30 of the Criminal Law provides that an offence committed by a company or other unit is criminally liable where the law provides for unit crime. Article 31 provides that where a unit commits a crime, it is fined and its directly responsible supervisors and other directly responsible persons are punished. The offence of falsifying special VAT invoices (Article 205) can be committed by a unit; in tax evasion cases (Article 201) criminal responsibility in practice often falls on natural persons.',
  'Whether an individual is pursued turns on whether they are a "directly responsible supervisor" or "other directly responsible person", assessed by participation in decisions, direct conduct, role and authority and any benefit — not simply by holding the title of legal representative or finance leader. A person nominal in role but uninvolved in operating decisions may be viewed quite differently from one who directed and carried out the conduct.',
  'Where the interests of the company and an individual diverge, separate representation may be needed — for example, the company emphasises transaction reality to reduce unit liability while the individual must explain non-participation in decisions; these positions need to be designed separately. Preserve early evidence of job duties, authorisation and approvals and of the extent of actual participation, rather than equating title with responsibility.'),

 ('crime', 'Can criminal liability still arise after the tax has been paid?',
  'Many companies assume that paying the tax settles the matter. That is true within limits, but not absolutely — the timing of payment, whether administrative handling is complete and any prior record all affect the outcome. Above all, this framework applies only to tax evasion, not to falsified invoices or fraudulent export refunds.',
  'Article 201(4) of the Criminal Law provides that where a person engages in the conduct in paragraph 1, pays the tax and late-payment surcharge and has fully complied with the administrative penalty after a recovery notice from the tax authority, criminal liability is not pursued; except where the person received a criminal penalty or two or more administrative penalties for tax evasion within five years. This administrative prerequisite and exemption mechanism is specific to tax evasion.',
  'Four situations need to be distinguished. Voluntary payment before a tax authority notice, where it is a first offence, leaves the widest room. Payment after a recovery notice, together with the surcharge and completion of the administrative penalty, falls within the statutory exemption. Payment after police have filed a case normally cannot rely on that administrative exemption, though it may still mitigate sentence. Cases involving falsified invoices or fraudulent export refunds work differently and cannot be analysed under the tax evasion framework. A prior criminal penalty, or two or more administrative penalties for tax evasion, within five years is a statutory exception.',
  'Establish the stage first — tax inspection, administrative handling or a filed criminal case — then assess the timing and method of payment. Payment is not merely a transfer of funds: the recovery notice, surcharge and completion of the administrative penalty are procedural elements. It should be progressed after professional assessment, with full records of payment evidence and administrative documents retained.'),

 ('crime', 'What circumstances may constitute the offence of falsifying special VAT invoices?',
  'When invoices and real transactions do not match, companies worry immediately. It is important to be clear that not every inconsistency is a crime — whether there was intent to obtain a tax credit fraudulently and whether tax was lost are central to distinguishing offence from non-offence, as recent judicial interpretation makes explicit.',
  'Article 205 of the Criminal Law defines the offence of falsifying special VAT invoices. Article 10 of the Interpretation of the Supreme People\'s Court and Supreme People\'s Procuratorate on Several Issues Concerning the Application of Law in Handling Criminal Cases of Endangering Tax Collection (Fa Shi [2024] No. 4) lists conduct constituting falsification, including issuing invoices without an actual transaction, issuing beyond an actual creditable amount, issuing through a fabricated counterparty and altering invoice electronic data. It also provides that issuance to inflate performance, obtain financing or secure loans, without intent to claim tax credits fraudulently and without resulting loss of tax through deduction, is not punished under this offence.',
  'Two points drive application. First, whether there was a real transaction — a genuine deal with mismatched amounts or parties differs from a wholly fabricated invoice. Second, whether there was intent to claim a tax credit fraudulently and a resulting tax loss. The offence has a unit form, so both the unit and responsible individuals may be pursued, a structure different from individual tax evasion cases.',
  'Place contracts, delivery records, fund flows, invoices and deduction details on one timeline and identify precisely where they diverge. Where anomalies appear, preserve first the material proving transaction reality and assess whether a deduction and tax loss have occurred; a blanket "reissue" or "red-letter reversal" does not necessarily remove the risk.'),

 ('crime', 'Can bail or non-approval of arrest be sought in tax-related criminal cases?',
  'When a person is detained, the urgent question for the family and company is whether release is possible. Bail and non-approval of arrest are different procedures operating at different stages; neither is automatic, and both depend on the alleged offence, the likely sentence and the assessment of social danger.',
  'Article 67 of the Criminal Procedure Law provides that bail may be granted where a person may receive public surveillance, criminal detention or a supplementary punishment alone; where a sentence of fixed-term imprisonment or above is likely but bail would not pose social danger; where the person is seriously ill, unable to care for themselves, pregnant or breastfeeding and bail would not pose social danger; or where the detention period has expired and the case is not concluded. On arrest, Article 81 allows the procuratorate to question the suspect and hear the defence lawyer\'s views when reviewing an arrest application.',
  'Tax cases have particular features here: because they turn heavily on funds, books and documentary evidence, the degree to which evidence has been secured affects the social-danger assessment; payment of tax and recovery of losses may be a relevant factor; and the non-violent nature of tax offences can leave room where conditions are met. Outcomes cannot be promised. At the investigation stage a lawyer can submit an opinion against approval of arrest or apply for bail.',
  'Instruct a lawyer early to meet the client and identify the alleged offence and case stage, then prepare supporting material: proof of residence and employment, family care responsibilities, and evidence of tax payment or recovery of losses. At the same time, avoid contradictory accounts between company and individual, which can weaken the defence position.'),

 ('crime', 'What should a company and the individual do when a finance leader is summoned by police?',
  'A summons to a finance leader often triggers panic or an urge to explain everything at once. But when the nature of the summons, the alleged offence and the person\'s actual involvement are still unclear, a rushed account can leave inconsistent records that are harder to explain later. Establish the procedural position before deciding how to respond.',
  'Under the Criminal Procedure Law, police may lawfully question and summon a suspect; the person must answer questions relevant to the case truthfully and may decline to answer questions unrelated to it. Whether a unit committed a crime is assessed separately, by reference to such matters as whether the conduct was carried out in the unit\'s name and whether proceeds went to the unit; it does not follow automatically from one person being summoned.',
  'The individual and the company have different concerns. The individual needs to assess whether they are a "directly responsible supervisor" or "other directly responsible person", turning on participation in decisions, direct conduct and role and authority. The company needs to review the relevant transactions and invoice flows and preserve job descriptions and approval records. Where interests diverge, separate representation may be needed rather than one position for both layers.',
  'Confirm the nature of the summons and the alleged offence, and whether any coercive measure has been imposed. In questioning, answer truthfully on matters within knowledge and avoid speculative answers on matters unknown. On the company side, preserve job descriptions and approval materials, map the business facts and invoice flows, and decide promptly whether legal representation is needed.'),

 # ---------- 4. Corporate tax compliance & planning ----------
 ('compliance', 'Where is the legal boundary for tax planning?',
  'Many companies treat tax planning as finding preferential policies, but what really determines risk is whether the arrangement rests on a real transaction. The line between planning and tax evasion often lies in whether the substance, commercial purpose, invoices and funds agree.',
  'A tax arrangement should rest on a real transaction and be consistent with contracts, invoices, funds and delivery. Risk typically arises where the substance does not match the paperwork, there is no commercial rationale, or the conditions for a policy do not apply; formal compliance alone is not decisive.',
  'The relevant rules are found in the Law on the Administration of Tax Collection and various tax normative documents, and whether a policy applies must be checked item by item. This is a general note; the specific matter must be verified against the law in force and reviewed by the lawyer.',
  'For a complex or high-value structure, arrange a compliance review before implementation. See the blog article "Where is the legal boundary for tax planning?" or the corporate tax compliance service page for the process.'),

 ('compliance', 'Which tax issues in a share transfer are often overlooked?',
  'A share transfer can look like a simple contract and registration change, but the tax focus is on whether the price is reasonable, how the tax base is determined and when filing is due. Overlooking these can lead to an assessment or a deemed price after closing.',
  'Common points include how the tax base is determined, differences between individual and corporate shareholders, assessment where the price is clearly low, instalment payment and closing arrangements, and the order of company registration change and tax filing; these must be checked by reference to the transferor and the deal structure.',
  'Rules on the tax base and deemed assessment follow the tax laws and regulations in force, and whether a price is clearly low depends on the specific transaction, subject to what the document states and review by the lawyer.',
  'Prepare the pricing basis, net-asset figures and a valuation note before signing. See the blog article "The tax dossier before a share transfer: price, tax base and documents."'),

 ('compliance', 'After a risk alert, can a company still do a compliance check?',
  'After a tax risk alert, many companies assume it is too late. In fact a risk alert is often still a window before formal review, when actively organising transactions and invoices can help contain the scope of the issue.',
  'The risk-alert stage is still a window for reviewing transaction and invoice processes, completing internal evidence and regularising later filings. The output is usually a risk list and a remediation order, focused on fixing the facts rather than reaching a conclusion on past matters.',
  'Adding documents, changing positions or deleting records during this window can increase risk. The relevant assessment follows the law in force and what the document states, subject to review by the lawyer.',
  'First check the scope and period named in the alert, then organise materials accordingly. See the blog article "From risk alert to formal audit: when to start a tax response plan."'),

 ('compliance', 'Can equity contributed in technology qualify for tax deferral?',
  'Contributing technology as equity may qualify for deferred tax treatment where conditions are met, but the scope of qualifying technology, ownership and filing requirements are all conditions — an appraisal alone does not establish eligibility.',
  'Where the conditions are met, deferred tax treatment may apply to qualifying technology commercialization contributed as equity, subject to the entity, ownership of the technology and filing requirements. Start by checking whether ownership is clear and the technology falls within the listed scope.',
  'Deferral is a preferential treatment under tax normative documents; the conditions and filing requirements follow the rules in force, and this note does not determine eligibility in any specific case, subject to review by the lawyer.',
  'Seek advice on the specific technology, ownership and deal structure, and prepare ownership evidence and the valuation basis.'),

 ('compliance', 'What does a compliance review typically produce?',
  'When commissioning a compliance review, companies want to know what they will receive. Its value lies in systematically mapping scattered risks and prioritising them, rather than giving a bare "no problem" conclusion.',
  'Usually a map of transaction and invoice flows, a list of risk points, a table of applicable rules, recommended remediation priorities and a list of evidence to retain. The output focuses on risk identification and remediation order and involves no promise as to outcome.',
  'A compliance review is a preventive governance tool; it cannot replace a tax authority determination and gives no guarantee as to the outcome of an inspection or audit. The relevant basis follows the law in force, subject to review by the lawyer.',
  'Define the scope and target transactions first, then work through the output list to implement remediation and retain evidence. See the corporate tax compliance service page for the process.'),

 # ---------- 5. Cross-border tax compliance ----------
 ('crossborder', 'Who files for income earned in China by a non-resident enterprise?',
  'In a foreign-related transaction, who files depends on whether the overseas entity has a place of business in China. Different structures allocate filing and withholding duties differently.',
  'Generally, distinguish whether the non-resident enterprise has a place of business in China: where it has no place of business and earns income sourced in China, the payer normally fulfils withholding obligations; where it has a place of business, income effectively connected with it is reported, and the reporting position relates to treaty benefits.',
  'Withholding and treaty benefits follow the Enterprise Income Tax Law, related normative documents and the applicable tax treaty; the specific assessment depends on the facts and what the document states, subject to review by the lawyer.',
  'First establish whether the overseas entity constitutes a place of business, where the income originates and which treaty applies, then determine the filing or withholding route. The service page maps cross-border payment filing duties.'),

 ('crossborder', 'Is tax recordation required for cross-border payments?',
  'Before paying abroad, companies often ask whether tax recordation is needed. It depends on the nature of the payment and whether a single payment reaches the threshold; the assessment normally precedes submission to the bank.',
  'Where a domestic institution makes a single payment abroad reaching a threshold for trade in services and similar items, tax recordation is generally required and provided to the bank; thresholds, covered items and procedures follow the rules in force. Absent an exemption, the decision cannot be made from the contract amount alone.',
  'Thresholds, covered items and procedures follow the rules in force, and this note does not determine any specific case, subject to review by the lawyer.',
  'See the blog article "Is tax recordation required for cross-border payments? What is the threshold?" for the relevant framework.'),

 ('crossborder', 'What records should be kept for cross-border transactions?',
  'After-the-fact review of a cross-border transaction often turns on whether the company can produce complete records showing the deal was genuine, the pricing reasonable and the funds traceable. Retention is not a formality but the basis for responding to review.',
  'It is advisable to keep contracts, invoices or statements, foreign exchange payment records, proof of services, transfer pricing materials and recordation receipts, so that the transaction substance, pricing basis and flow of funds corroborate one another.',
  'Documentation requirements and filing duties follow the rules in force and the applicable treaty; the specific position depends on the facts, subject to review by the lawyer.',
  'Build the file by transaction and keep pricing evidence and fund-flow records in the same timeline. See the cross-border tax compliance service page for the process.'),

 ('crossborder', 'How is permanent establishment risk identified?',
  'Permanent establishment risk turns less on a single trip and more on the overall pattern of activity in China. Different treaties set different thresholds, so the applicable treaty must be identified first.',
  'Usually by the duration of the overseas individual\'s stay in China, whether a place of business exists, and whether contracts are concluded in the enterprise\'s name; treaty positions differ and must be checked item by item under the applicable treaty.',
  'The definition and thresholds follow the applicable treaty and domestic law, and conclusions differ between treaties; this note does not replace an assessment of the specific case, subject to review by the lawyer.',
  'Map overseas personnel\'s itinerary and authority in China, then assess against the applicable treaty. See the FAQ "What records should be kept for cross-border transactions?" for the document checklist.'),

 ('crossborder', 'What is needed for related-party transactions?',
  'The central question in a cross-border related-party transaction is whether pricing is arm\'s length. Demonstrating that requires a structured set of materials rather than a single statement.',
  'Chiefly an explanation of the relationship, pricing methods, comparability analysis and functional, risk and asset analyses, showing that pricing follows the arm\'s length principle, organized and retained in line with documentation requirements.',
  'Contemporaneous documentation and retention requirements follow the Enterprise Income Tax Law and special tax adjustment rules; thresholds and content follow the rules in force, subject to review by the lawyer.',
  'Organise materials along four lines — relationship, functions and risks, pricing method and comparability — and note when each document was created. See the blog article "What transfer pricing documents are needed for related-party transactions?"'),

 # ---------- 6. Instruction and working together ----------
 ('coop', 'What is the difference between a tax lawyer and a certified tax agent?',
  'Businesses often conflate "tax lawyer" and "tax agent" because both deal with tax matters. Their training, regulatory basis and focus differ, however, and understanding the difference helps decide who should handle a given problem — or whether both are needed.',
  'A tax lawyer is a person admitted to practise as a lawyer, regulated by the Lawyers Law, whose work centres on legal interpretation, procedural rights, dispute resolution and criminal defence. A certified tax agent passes the professional qualification and practises in filing, tax verification, tax advisory and planning. Attorney Zeng Taiping holds both lawyer and tax accountant qualifications and can work across the two perspectives.',
  'In practice, filing accuracy, tax computation and verification reports are commonly handled by tax agent firms; questions of legal characterisation, reconsideration and litigation, hearing procedure and criminal exposure fall within the lawyer\'s core work. Cases often span both — tax computation needs a tax-specialist review while route selection and deadline management belong to the lawyer.',
  'Decide by the nature of the question: filing or computation issues can often be resolved efficiently by a tax adviser; questions such as "does this amount to tax evasion", "reconsideration or litigation" or "is there criminal exposure" call for a tax lawyer. In complex matters, collaboration between the two is often more effective than a single perspective.'),

 ('coop', 'How are a tax lawyer\'s fees determined?',
  'Fees are a practical question before instruction. Tax cases vary widely in amount, complexity and procedural stage, so fees are generally agreed on the basis of the specific case and scope of service, and set out in the engagement agreement.',
  'Legal fees are generally determined by the type of case, amount in dispute, scope of work, complexity, time involved and procedural stage. Compliance reviews, retainer advisory work and legal consultations may be charged as an agreed fixed fee based on scope and workload; administrative reconsideration, litigation and tax-related criminal defence are determined by reference to complexity and stage. The specific charging method and fee scope are governed by the engagement agreement.',
  'One boundary should be clear: this page makes no promise as to outcome, and fees are not presented as guaranteed against results. At the discussion stage you can set out the case stage and the core issues to define the scope of work — a stage assessment, a discrete legal opinion, or engagement across several procedures. Different scopes produce different fee structures; comparing quotes before the scope is defined is of limited value.',
  'Bring the tax documents, the current stage and an approximate amount in dispute to the first conversation so the work can be scoped concretely. Fees, scope and the rights and obligations of both parties are set out in the written engagement agreement; it is sensible to agree the scope first, then discuss the fee arrangement.'),

 ('coop', 'Can a lawyer be instructed for just one stage of a tax case?',
  'Many companies do not want to commit to full engagement and would rather instruct a lawyer for one segment — an assessment on whether to seek reconsideration, representation at a hearing, or a bail application. Stage-by-stage instruction is possible in practice, provided the boundaries are agreed at the outset.',
  'The scope of legal services is governed by the engagement agreement and may cover a specific matter or procedural stage, such as a stage assessment, hearing representation, reconsideration or litigation representation, or representation and bail applications in criminal proceedings. Each stage\'s work content, deliverables and fee should be agreed separately.',
  'The boundary is that a stage service covers only the agreed matter and does not automatically extend to other procedures. Completing hearing representation, for example, does not carry over into reconsideration or litigation unless further instruction is agreed; in criminal cases the investigation, review-for-prosecution and trial stages are usually agreed separately. Stages also need to connect — if representation changes or is added, handover of materials and consistency of position matter.',
  'Start with the specific question most needing an answer and define the scope accordingly — separating "an initial assessment" from "full representation" helps control cost. Once the stage is complete, decide whether to move to the next based on how the case has developed, rather than committing at the outset to services beyond what is actually needed.'),

 ('coop', 'We already work with an accounting or tax firm — do we still need a tax lawyer?',
  'Companies with an established accounting or tax adviser often wonder whether a lawyer would duplicate their work. The two professions play different roles in tax matters; whether a lawyer is needed depends on whether the issue has reached legal judgment and procedural dispute.',
  'Accounting and tax firms focus on financial accounting, tax filing, verification and planning; a tax lawyer focuses on legal interpretation, procedural rights, dispute resolution and criminal defence. Attorney Zeng Taiping holds both lawyer and tax accountant qualifications and can connect the two perspectives, while the lawyer\'s practice remains legal services.',
  'The test is the nature of the question. If the dispute stays at "how is the tax calculated, how is the filing corrected", the existing tax team can usually handle it. When it turns to "does this constitute tax evasion, which remedy route applies, how are hearing and reconsideration deadlines managed, is there criminal exposure", it enters the lawyer\'s domain. Some cases need both — a tax specialist checks the figures and accounts while the lawyer handles legal characterisation and procedure.',
  'Arrange an independent legal assessment when a legal characterisation dispute arises, a disposition or penalty decision is received, or a criminal-risk signal appears. An existing tax adviser is not redundant: having facts and figures prepared by the team that knows them, and legal judgment provided by the lawyer, is often a clearer and more cost-effective division of work.'),

 ('coop', 'Once I instruct a lawyer, how will my company\'s materials and commercial information be kept confidential?',
  'Before instructing, companies reasonably worry about handing over books, contracts and commercial arrangements. Tax materials often contain core business information, so confidentiality is both a professional obligation and something that should be made concrete in the engagement.',
  'Article 38 of the Lawyers Law requires lawyers to keep state secrets, commercial secrets and clients\' privacy they learn in practice. Under professional rules, lawyers are bound to keep confidential information about a client learned in the course of practice; the duty survives the end of the engagement, subject to exceptions required by law.',
  'The lawyer\'s duty covers client information learned in practice, but the specific confidentiality scope, how materials are used and how they are returned or destroyed should be set out in the agreement. At the discussion stage, provide staged materials and a factual outline rather than complete ledgers or sensitive personal data; for highly sensitive material, agree on designated custody, limited use and controlled transfer methods.',
  'Include a confidentiality clause and material-handling terms in the engagement agreement, keep a handover list and agree retention or return periods. For particularly sensitive business models or client information, state the confidentiality requirement at the outset so the lawyer can put an appropriate receiving and custody process in place.'),

 ('coop', 'Can companies outside Chengdu, or cases elsewhere, be handled?',
  'Out-of-town companies often wonder whether a Chengdu-based lawyer can act on their matter. Distance is usually not the obstacle: tax legal work depends heavily on documents and procedural deadlines. Suitability turns on jurisdiction, case stage and how materials are obtained.',
  'Lawyers are not restricted by geography in accepting instructions. Tax cases have jurisdiction rules for reconsideration, litigation and criminal proceedings, determined by the specific authority and document; document handover, on-site communication and court attendance are arranged according to the stage.',
  'By case type, compliance reviews, legal opinions and preparation of reconsideration or litigation materials are largely document-based and usually present no substantive barrier remotely. Matters needing on-site work — inspection-stage communication, hearings, court appearances or client visits — require arrangements around location and timing. Suitability for remote engagement depends on how much on-site work the case requires, not on where the company is based.',
  'State the company\'s location, the authority named in the document and the current procedural stage so we can assess which work can be done remotely and what needs an on-site arrangement. Remote matters especially benefit from a clear handover list and agreed communication checkpoints, so deadlines are not put at risk by distance.'),
]


# Normalise (group, question, p1, p2, p3, p4) into (group, question, answer).
def _normalize(rows):
    out = []
    for r in rows:
        if len(r) == 6:
            g, q, *paras = r
            out.append((g, q, '</p><p>'.join(paras)))
        else:
            out.append(r)
    return out

EN_GLOBAL_FAQ = _normalize(EN_GLOBAL_FAQ)

REVIEW_NOTE = ''

# ---------------------------------------------------------------- 结构化数据
# 后台（content/articles）新写的文章，供 /blog/ 列表页与各服务领域页渲染
CMS_ARTICLES = []

# ---------------------------------------------------------------- 业务领域归并
# 五个业务领域：服务页「推荐文章」与专栏筛选标签共用同一套领域键。
# key = 领域中文名（后台 category / related_area 使用），value = 相关参数。
AREAS = {
  '税务稽查应对':     dict(key='audit',      anchor='area-audit',      page='/tax-audit/',          short='税务稽查', en='Tax Audit Response'),
  '税务争议处理':     dict(key='dispute',    anchor='area-dispute',    page='/tax-dispute/',        short='税务争议', en='Tax Dispute Resolution'),
  '涉税刑事辩护':     dict(key='crime',      anchor='area-crime',      page='/tax-crime-defense/',  short='涉税刑事', en='Tax-Related Criminal Defense'),
  '企业税务合规与筹划': dict(key='compliance',  anchor='area-compliance',  page='/tax-compliance/',      short='企业合规', en='Corporate Tax Compliance'),
  '跨境税务合规':     dict(key='crossborder', anchor='area-crossborder', page='/cross-border-tax/',   short='跨境税务', en='Cross-Border Tax Compliance'),
}
AREA_ORDER = ['税务稽查应对', '税务争议处理', '涉税刑事辩护', '企业税务合规与筹划', '跨境税务合规']
# 后台旧栏目值 -> 新领域（兼容线上两篇只读旧 category 的文章）
OLD_CATEGORY_TO_AREA = {
  '稽查应对': '税务稽查应对', '争议救济': '税务争议处理', '刑事风险': '涉税刑事辩护',
  '合规实务': '企业税务合规与筹划', '实务观察': '企业税务合规与筹划',
}
ARTICLE_TYPES = ['实务解析', '案例复盘', '规则观察', '常见问答']
ARTICLE_TYPE_KEYS = set(ARTICLE_TYPES)

def normalize_area(value):
    """把后台 category / related_area 归一到五个领域名；未识别返回空串。"""
    v = (value or '').strip()
    if v in AREAS:
        return v
    return OLD_CATEGORY_TO_AREA.get(v, '')

def article_area(a):
    """文章主领域：优先用归一后的 category，其次按 slug 关键词兜底。"""
    area = normalize_area(a.get('category', ''))
    if area:
        return area
    slug = (a.get('slug', '') or '').lower()
    if any(k in slug for k in ('late-fee', 'remedy', 'reconsideration', 'dispute', 'tax-decision')):
        return '税务争议处理'
    if any(k in slug for k in ('cross-border', 'tire', 'export', 'customs')):
        return '跨境税务合规'
    if any(k in slug for k in ('virtual-invoice', 'crime', 'evasion', 'criminal')):
        return '涉税刑事辩护'
    if any(k in slug for k in ('audit', 'inspection', 'notice')):
        return '税务稽查应对'
    return '企业税务合规与筹划'

def article_type(a):
    t = (a.get('article_type', '') or '').strip()
    return t if t in ARTICLE_TYPE_KEYS else '实务解析'

def _jsonld_en(rel, meta):
    POSTAL = {'@type': 'PostalAddress', 'streetAddress': ADDRESS,
              'addressLocality': 'Chengdu', 'addressRegion': 'Sichuan', 'addressCountry': 'CN'}
    graphs = [
      {
        '@type': 'Organization', '@id': BASE + '/en/#organization',
        'name': FIRM_EN, 'url': 'https://sgla.com/',
        'address': POSTAL, 'telephone': PHONE_TEL,
      },
      {
        '@type': 'Person', '@id': BASE + '/en/#person',
        'name': 'Zeng Taiping', 'jobTitle': 'Lawyer, tax accountant, patent agent',
        'description': 'Lawyer at SGLA LAW FIRM, Chengdu, with a multidisciplinary background in law, taxation and engineering. Member of the SGLA National Fiscal & Tax Law Committee and the China Certified Tax Agents Association; former practicing tax accountant at Zhonghui Zhigu (Sichuan) Tax Accountants\' Firm (5A-rated), with dual practice experience in a tax accounting firm and a law firm.',
        'worksFor': {'@id': BASE + '/en/#organization'},
        'hasCredential': [
          {'@type': 'EducationalOccupationalCredential', 'credentialCategory': 'professional certification', 'name': 'PRC Lawyer License', 'identifier': LICENSE},
          {'@type': 'EducationalOccupationalCredential', 'credentialCategory': 'professional certification', 'name': 'Tax Accountant'},
          {'@type': 'EducationalOccupationalCredential', 'credentialCategory': 'professional certification', 'name': 'Patent Agent'},
        ],
        'memberOf': [
          {'@type': 'Organization', 'name': 'SGLA National Fiscal & Tax Law Committee'},
          {'@type': 'Organization', 'name': 'China Certified Tax Agents Association'},
        ],
        'knowsAbout': ['Tax audit response','Tax dispute resolution','Tax-related criminal defense','Invoice disputes','Export tax refunds','Corporate tax compliance','Cross-border tax compliance','IP transactions and technology commercialization'],
        'url': BASE + '/en/lawyer/',
        'sameAs': ['https://sgla.com/LawyerDetail/372933'],
      },
      {
        '@type': 'LegalService',
        '@id': BASE + '/en/#legalservice',
        'name': 'Chengdu Tax Lawyer · Zeng Taiping',
        'description': 'Tax audit response, tax dispute resolution, tax-related criminal defense, corporate tax compliance and cross-border tax compliance in Chengdu, Sichuan and nationwide in China.',
        'url': BASE + '/en/',
        'telephone': PHONE_TEL,
        'email': EMAIL,
        'image': BASE + '/assets/hero-pen.webp',
        'address': POSTAL,
        'areaServed': [
          {'@type': 'AdministrativeArea', 'name': 'Chengdu'},
          {'@type': 'AdministrativeArea', 'name': 'Sichuan'},
          {'@type': 'Country', 'name': 'China'},
        ],
        'keywords': KEYWORDS_EN,
        'provider': {'@id': BASE + '/en/#organization'},
        'employee': {'@id': BASE + '/en/#person'},
      },
      {
        '@type': 'WebSite', '@id': BASE + '/en/#website',
        'name': 'Chengdu Tax Lawyer · Zeng Taiping', 'url': BASE + '/en/',
        'inLanguage': 'en', 'publisher': {'@id': BASE + '/en/#organization'},
      },
      {
        '@type': 'WebPage', '@id': BASE + rel + '#webpage',
        'url': BASE + rel, 'name': meta['h1'],
        'isPartOf': {'@id': BASE + '/en/#website'}, 'inLanguage': 'en',
      },
    ]
    if rel in EN_SERVICE_FAQS:
        graphs.append({
          '@type': 'FAQPage', '@id': BASE + rel + '#faq',
          'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                         for q, a in EN_SERVICE_FAQS[rel]]
        })
    if rel == '/en/faq/':
        graphs.append({
          '@type': 'FAQPage', '@id': BASE + '/en/faq/#faq',
          'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                         for _, q, a in EN_GLOBAL_FAQ]
        })
    if rel != '/en/':
        crumbs = [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE + '/en/'}]
        labels = {'tax-audit':'Tax Audit Response','tax-dispute':'Tax Dispute Resolution',
                  'tax-crime-defense':'Tax-Related Criminal Defense','tax-compliance':'Corporate Tax Compliance',
                  'cross-border-tax':'Cross-Border Tax Compliance','lawyer':'Attorney Zeng Taiping',
                  'referral':'Co-Counsel Cooperation','faq':'FAQ','contact':'Contact & Appointment'}
        parts = [p for p in rel.strip('/').split('/') if p and p != 'en']
        for i, p in enumerate(parts, start=2):
            crumbs.append({'@type': 'ListItem', 'position': i, 'name': labels.get(p, p),
                           'item': BASE + '/en/' + '/'.join(parts[:i-1]) + '/'})
        graphs.append({'@type': 'BreadcrumbList', '@id': BASE + rel + '#breadcrumb', 'itemListElement': crumbs})
    return {'@context': 'https://schema.org', '@graph': graphs}

def jsonld_page(rel, meta):
    is_en = meta.get('lang') == 'en'
    if is_en:
        return _jsonld_en(rel, meta)
    graphs = []
    # 实体拆分：律所(Organization) / 律师(Person) / 服务(LegalService) / 网站(WebSite)，用 @id 关联
    POSTAL = {'@type': 'PostalAddress', 'streetAddress': ADDRESS,
              'addressLocality': '成都市', 'addressRegion': '四川省', 'addressCountry': 'CN'}
    graphs.append({
      '@type': 'Organization', '@id': BASE + '/#organization',
      'name': FIRM, 'url': 'https://sgla.com/',
      'address': POSTAL, 'telephone': PHONE_TEL,
    })
    graphs.append({
      '@type': 'Person', '@id': BASE + '/#person',
      'name': NAME, 'jobTitle': '律师、税务师、专利代理师',
      'description': '曾太平律师，执业于上海中联（成都）律师事务所，具有法律、财税与工程技术复合背景，持有律师、税务师、专利代理师三重专业资格，担任中联全国财税法律专业委员会委员、中国注册税务师协会会员；曾任中汇智谷（四川）税务师事务所（5A级）执业税务师，具有税务师事务所与律师事务所双重执业经历。核心业务涵盖税务稽查应对、税务争议解决、涉税刑事辩护、发票争议、出口退税及企业税务合规，并办理刑事案件近七十件。',
      'image': BASE + '/assets/lawyer-portrait.webp',
      'worksFor': {'@id': BASE + '/#organization'},
      'hasCredential': [
        {'@type': 'EducationalOccupationalCredential', 'credentialCategory': 'professional certification', 'name': '中华人民共和国律师执业证', 'identifier': LICENSE},
        {'@type': 'EducationalOccupationalCredential', 'credentialCategory': 'professional certification', 'name': '税务师资格'},
        {'@type': 'EducationalOccupationalCredential', 'credentialCategory': 'professional certification', 'name': '专利代理师资格'},
      ],
      'knowsAbout': ['税务稽查应对','税务争议处理','涉税刑事辩护','发票争议','出口退税','企业税务合规与筹划','跨境税务','股权转让与并购重组涉税','知识产权交易与科技成果转化税务'],
      'memberOf': [
        {'@type': 'Organization', 'name': '中联全国财税法律专业委员会'},
        {'@type': 'Organization', 'name': '中国注册税务师协会'},
      ],
      'url': BASE + '/lawyer/',
      'email': EMAIL,
      'sameAs': ['https://sgla.com/LawyerDetail/372933'],
    })
    graphs.append({
      '@type': 'LegalService',
      '@id': BASE + '/#legalservice',
      'name': '成都税务律师 · 曾太平',
      'description': '为成都及四川企业及其实际控制人、股东与高级管理人员处理税务稽查应对、税务争议、涉税刑事辩护、企业税务合规与跨境税务。',
      'url': BASE + '/',
      'telephone': PHONE_TEL,
      'email': EMAIL,
      'image': BASE + '/assets/hero-pen.webp',
      'address': POSTAL,
      'areaServed': [
        {'@type': 'AdministrativeArea', 'name': '成都市'},
        {'@type': 'AdministrativeArea', 'name': '四川省'},
        {'@type': 'Country', 'name': '中国'},
      ],
      'openingHoursSpecification': {'@type': 'OpeningHoursSpecification',
        'dayOfWeek': ['Monday','Tuesday','Wednesday','Thursday','Friday'],
        'opens': '09:00', 'closes': '18:00'},
      'knowsAbout': ['税务稽查应对','税务争议处理','涉税刑事辩护','骗取出口退税罪辩护','企业税务合规与筹划','跨境税务'],
      'keywords': KEYWORDS_ZH,
      'provider': {'@id': BASE + '/#organization'},
      'employee': {'@id': BASE + '/#person'},
    })
    graphs.append({
      '@type': 'WebSite', '@id': BASE + '/#website',
      'name': '成都税务律师 · 曾太平', 'url': BASE + '/',
      'inLanguage': 'zh-CN',
      'publisher': {'@id': BASE + '/#organization'},
    })
    # 律师介绍页用 ProfilePage 承载人物实体（GEO：把 Person 与其主页明确对应）
    if rel == '/lawyer/':
        graphs.append({
          '@type': 'ProfilePage', '@id': BASE + rel + '#webpage',
          'url': BASE + rel, 'name': meta['h1'],
          'isPartOf': {'@id': BASE + '/#website'},
          'inLanguage': 'zh-CN',
          'mainEntity': {'@id': BASE + '/#person'},
          'about': {'@id': BASE + '/#person'},
        })
    else:
        graphs.append({
          '@type': 'WebPage', '@id': BASE + rel + '#webpage',
          'url': BASE + rel, 'name': meta['h1'],
          'isPartOf': {'@id': BASE + '/#website'},
          'inLanguage': 'zh-CN',
        })
    # 代表案例页：用 ItemList 标注五组案例，条目指向同一律师实体
    if rel == '/cases/':
        graphs.append({
          '@type': 'ItemList', '@id': BASE + rel + '#cases',
          'name': '代表性涉税案例',
          'itemListElement': [
            {'@type': 'ListItem', 'position': i, 'name': t}
            for i, t in enumerate(CASE_TITLES, 1)
          ],
        })
    if rel in SERVICE_FAQS:
        graphs.append({
          '@type': 'FAQPage', '@id': BASE + rel + '#faq',
          'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                         for q, a in SERVICE_FAQS[rel]]
        })
    if rel == '/faq/':
        graphs.append({
          '@type': 'FAQPage', '@id': BASE + '/faq/#faq',
          'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                         for _, q, a in GLOBAL_FAQ]
        })
    if rel.startswith('/blog/') and rel != '/blog/':
        graphs.append({
          '@type': 'Article', '@id': BASE + rel + '#article',
          'headline': meta['h1'], 'description': meta['desc'],
          # 统一作者实体：引用首页 #person，使全站作者指向同一可核验的律师实体（GEO 实体关联）
          'author': {'@id': BASE + '/#person'},
          'publisher': {'@id': BASE + '/#organization'},
          'datePublished': meta['date'], 'dateModified': meta['modified'],
          'mainEntityOfPage': BASE + rel,
          'image': BASE + '/assets/' + meta['og'],
        })
    if rel != '/':
        parts = [p for p in rel.strip('/').split('/') if p]
        crumbs = [{'@type': 'ListItem', 'position': 1, 'name': '首页', 'item': BASE + '/'}]
        labels = {'tax-audit':'税务稽查应对','tax-dispute':'税务争议处理','tax-crime-defense':'涉税刑事辩护',
                  'tax-compliance':'企业税务合规与筹划','cross-border-tax':'跨境税务','lawyer':'曾太平律师',
                  'referral':'同行合作','faq':'常见问题','blog':'律师专栏','contact':'联系与预约','cases':'代表案例',
                  'privacy':'隐私政策','tax-audit-notice-first-step':'收到税务检查通知书后如何应对',
                  'virtual-invoice-criminal-risk':'虚开发票刑事风险识别','reconsideration-or-litigation':'税务复议还是诉讼','videos':'律师视频',
                  'guides':'专题','tax-procedure-deadlines':'税务程序与关键期限'}
        # 后台发布的文章没有固定中文标签，末级面包屑改用文章标题，避免把网址短名暴露在标题上方。
        if rel.startswith('/blog/') and parts:
            if parts[-1] not in labels and meta.get('h1'):
                labels[parts[-1]] = meta['h1']
        for i, p in enumerate(parts, start=2):
            crumbs.append({'@type':'ListItem','position':i,'name':labels.get(p,p),
                           'item': BASE + '/' + '/'.join(parts[:i-1]) + '/'})
        graphs.append({'@type':'BreadcrumbList','@id':BASE + rel + '#breadcrumb','itemListElement':crumbs})
    return {'@context':'https://schema.org','@graph':graphs}

FAQ_LAYERS_ZH = ('简要回答', '法律依据与规则', '判断重点', '实务建议')
FAQ_LAYERS_EN = ('Short answer', 'Legal basis and rules', 'How to assess', 'Practical steps')

def faq_answer_html(a, is_en=False):
    FAQ_LAYERS = FAQ_LAYERS_EN if is_en else FAQ_LAYERS_ZH
    """把 FAQ 答案拆成四层：简要回答 / 法律依据与规则 / 判断重点 / 实务建议。

    四段结构在数据源中已固定，这里只加分层标签，使读者与 AI 都能单独取用第一段
    （第一段即可独立成立，避免只被摘取后半段时丢失适用条件）。
    段数不足四条时按顺序标注，不强行补足。
    """
    paras = [p for p in str(a).split('</p><p>') if p.strip()]
    if len(paras) < 2:
        return '<p>%s</p>' % a
    out = []
    for idx, p in enumerate(paras[:4]):
        label = FAQ_LAYERS[idx] if idx < len(FAQ_LAYERS) else ''
        if label:
            out.append('<p><strong class="faq-layer">%s：</strong>%s</p>' % (label, p))
        else:
            out.append('<p>%s</p>' % p)
    # 超过四段的剩余内容原样保留
    for p in paras[4:]:
        out.append('<p>%s</p>' % p)
    return ''.join(out)

def faq_html(items, anchor_prefix='faq', is_en=False):
    out = ['<div class="faq-list">']
    for i, (q, a) in enumerate(items, 1):
        out.append('<details class="faq-item" id="%s-%d"><summary><span class="faq-q">%s</span><span class="faq-icon" aria-hidden="true">＋</span></summary><div class="faq-a">%s</div></details>' % (anchor_prefix, i, html.escape(q), faq_answer_html(a, is_en=is_en)))
    out.append('</div>')
    return '\n'.join(out)

def breadcrumb(rel, meta=None):
    if rel == '/': return ''
    parts = [p for p in rel.strip('/').split('/') if p]
    labels = {'tax-audit':'税务稽查应对','tax-dispute':'税务争议处理','tax-crime-defense':'涉税刑事辩护',
              'tax-compliance':'企业税务合规与筹划','cross-border-tax':'跨境税务','lawyer':'曾太平律师',
              'referral':'同行合作','faq':'常见问题','blog':'律师专栏','contact':'联系与预约','cases':'代表案例',
              'privacy':'隐私政策','tax-audit-notice-first-step':'收到税务检查通知书后如何应对',
              'virtual-invoice-criminal-risk':'虚开发票刑事风险识别','reconsideration-or-litigation':'税务复议还是诉讼','videos':'律师视频',
                  'guides':'专题','tax-procedure-deadlines':'税务程序与关键期限'}
    # 文章页不再输出末级面包屑：既不露出网址短名，也不在标题上方重复一小段标题。
    # 只保留「首页 / 律师专栏」两级，分隔符不再多出一条斜线。
    if rel.startswith('/blog/') and len(parts) > 1:
        parts = parts[:-1]
    li = ['<li><a href="/">首页</a></li>']
    for i, p in enumerate(parts):
        href = '/' + '/'.join(parts[:i+1]) + '/'
        li.append('<li><a href="%s">%s</a></li>' % (href, html.escape(labels.get(p, p))))
    return '<nav class="breadcrumb" aria-label="面包屑导航"><ol>%s</ol></nav>' % ''.join(li)

def en_breadcrumb(rel, meta=None):
    if rel in ('/en/', ''): return ''
    parts = [p for p in rel.strip('/').split('/') if p]
    # 去掉开头的 en
    if parts and parts[0] == 'en':
        parts = parts[1:]
    labels = {'tax-audit':'Tax Audit Response','tax-dispute':'Tax Dispute Resolution',
              'tax-crime-defense':'Tax-Related Criminal Defense','tax-compliance':'Corporate Tax Compliance',
              'cross-border-tax':'Cross-Border Tax Compliance','lawyer':'Attorney Zeng Taiping',
              'referral':'Co-Counsel Cooperation','faq':'FAQ','contact':'Contact & Appointment',
              'privacy':'Privacy Policy'}
    li = ['<li><a href="/en/">Home</a></li>']
    for i, p in enumerate(parts):
        href = '/en/' + '/'.join(parts[:i+1]) + '/'
        li.append('<li><a href="%s">%s</a></li>' % (href, html.escape(labels.get(p, p))))
    return '<nav class="breadcrumb" aria-label="Breadcrumb"><ol>%s</ol></nav>' % ''.join(li)

HEADER = '''<a class="skip-link" href="#main">跳至正文</a>
<header class="site-header" id="top">
  <div class="header-inner">
    <a class="brand" href="/" aria-label="成都税务律师 首页"><span class="brand-cn">成都税务律师</span><span class="brand-en">成都 · 税务法律服务</span></a>
    <nav class="main-nav" aria-label="主导航">
      <a href="/">首页</a>
      <div class="nav-dropdown">
        <button class="nav-dropdown-btn" type="button" aria-haspopup="true" aria-expanded="false">服务领域<span class="nav-caret" aria-hidden="true">▾</span></button>
        <div class="nav-dropdown-menu">
          <a href="/tax-audit/">税务稽查应对</a>
          <a href="/tax-dispute/">税务争议处理</a>
          <a href="/tax-crime-defense/">涉税刑事辩护</a>
          <a href="/tax-compliance/">企业税务合规与筹划</a>
          <a href="/cross-border-tax/">跨境税务</a>
        </div>
      </div>
      <a href="/lawyer/">律师介绍</a><a href="/blog/">律师专栏</a><a href="/faq/">常见问题</a>
    </nav>
    <div class="header-actions"><a class="header-phone" href="tel:%s">电话 %s</a><a class="btn btn-copper header-cta" href="/contact/">预约咨询</a></div>
    <button class="menu-toggle" type="button" aria-label="打开菜单" aria-expanded="false" aria-controls="mobileMenu"><span></span><span></span><span></span></button>
  </div>
  <div class="mobile-menu" id="mobileMenu" aria-hidden="true"><nav aria-label="手机导航">
    <a href="/tax-audit/">税务稽查应对</a><a href="/tax-dispute/">税务争议处理</a><a href="/tax-crime-defense/">涉税刑事辩护</a><a href="/tax-compliance/">企业税务合规</a><a href="/cross-border-tax/">跨境税务</a><a href="/lawyer/">律师介绍</a><a href="/referral/">同行合作</a><a href="/blog/">律师专栏</a><a href="/faq/">常见问题</a><a href="/contact/">联系预约</a><a href="%%EN_HREF%%" lang="en">EN / English</a>
  </nav><a class="btn btn-copper" href="/contact/">预约咨询</a><a class="mobile-phone" href="tel:%s">电话咨询 %s</a></div>
</header>''' % (PHONE_TEL, PHONE_DISPLAY, PHONE_TEL, PHONE_DISPLAY)

FOOTER = '''<footer class="site-footer">
  <div class="footer-top">
    <div class="footer-col footer-about"><p class="footer-kicker">上海中联（成都）律师事务所</p><p class="footer-name">成都税务律师 · 曾太平</p><p class="review-note">本站内容仅供一般性参考，不构成正式法律意见。</p></div>
    <div class="footer-col"><h2>服务领域</h2><a href="/tax-audit/">税务稽查应对</a><a href="/tax-dispute/">税务争议处理</a><a href="/tax-crime-defense/">涉税刑事辩护</a><a href="/tax-compliance/">企业税务合规与筹划</a><a href="/cross-border-tax/">跨境税务</a></div>
    <div class="footer-col"><h2>了解律师</h2><a href="/lawyer/">曾太平律师介绍</a><a href="/cases/">代表案例</a><a href="/guides/">税务法律专题</a><a href="/referral/">同行合作</a><a href="/faq/">常见问题</a><a href="/contact/">联系与预约</a><a href="/privacy/">隐私政策</a></div>
    <div class="footer-col"><h2>律师专栏</h2><a href="/blog/tax-audit-notice-first-step/">收到税务检查通知书后如何应对</a><a href="/blog/virtual-invoice-criminal-risk/">虚开发票刑事风险识别</a><a href="/blog/reconsideration-or-litigation/">税务复议还是诉讼</a><a href="/blog/">全部文章</a></div>
    <div class="footer-col"><h2>联系方式</h2><p>执业证号：%s</p><p>%s</p><a href="tel:%s">电话咨询 %s</a><a href="mailto:%s">%s</a><p>扫码添加律师微信</p><img src="/assets/wechat-qr.webp" alt="成都税务律师曾太平微信二维码" width="120" height="120" loading="lazy"></div>
  </div>
  <div class="footer-bottom"><span>© 成都税务律师 · %s</span></div>
</footer>
<div class="mobile-action-bar" aria-label="快捷操作"><a href="tel:%s" style="color:#fff!important;font-weight:700!important"><span aria-hidden="true">☎</span>电话咨询</a><a href="/contact/#wechat-contact" style="color:#fff!important;font-weight:700!important"><span aria-hidden="true">✚</span>加微信</a><a href="/contact/" style="background:#7a4f20!important;color:#fff!important;font-weight:700!important"><span aria-hidden="true">▣</span>预约咨询</a></div>
''' % (LICENSE, ADDRESS, PHONE_TEL, PHONE_DISPLAY, EMAIL, EMAIL, FIRM, PHONE_TEL)

EN_HEADER = '''<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header" id="top">
  <div class="header-inner">
    <a class="brand" href="/en/" aria-label="Chengdu Tax Lawyer home"><span class="brand-cn">Chengdu Tax Lawyer</span><span class="brand-en">SGLA LAW FIRM</span></a>
    <nav class="main-nav" aria-label="Main navigation">
      <div class="nav-dropdown">
        <button class="nav-dropdown-btn" type="button" aria-haspopup="true" aria-expanded="false">Practice areas<span class="nav-caret" aria-hidden="true">▾</span></button>
        <div class="nav-dropdown-menu">
          <a href="/en/tax-audit/">Tax Audit Response</a>
          <a href="/en/tax-dispute/">Tax Dispute Resolution</a>
          <a href="/en/tax-crime-defense/">Tax-Related Criminal Defense</a>
          <a href="/en/tax-compliance/">Corporate Tax Compliance &amp; Planning</a>
          <a href="/en/cross-border-tax/">Cross-Border Tax Compliance</a>
        </div>
      </div>
      <a href="/en/lawyer/">The Lawyer</a><a href="/en/faq/">FAQ</a><a href="/en/contact/">Contact</a>
    </nav>
    <div class="header-actions"><a class="lang-link" href="%%ZH_HOME%%" lang="zh-CN">中文</a><a class="header-phone" href="tel:%s">Call %s</a><a class="btn btn-copper header-cta" href="/en/contact/">Book</a></div>
    <button class="menu-toggle" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mobileMenu"><span></span><span></span><span></span></button>
  </div>
  <div class="mobile-menu" id="mobileMenu" aria-hidden="true"><nav aria-label="Mobile navigation">
    <a href="/en/tax-audit/">Tax Audit Response</a><a href="/en/tax-dispute/">Tax Dispute Resolution</a><a href="/en/tax-crime-defense/">Tax-Related Criminal Defense</a><a href="/en/tax-compliance/">Corporate Tax Compliance</a><a href="/en/cross-border-tax/">Cross-Border Tax Compliance</a><a href="/en/lawyer/">Attorney Zeng Taiping</a><a href="/en/faq/">FAQ</a><a href="/en/contact/">Contact &amp; Appointment</a><a class="lang-link" href="%%ZH_HOME%%" lang="zh-CN">中文版</a>
  </nav><a class="btn btn-copper" href="/en/contact/">Book a consultation</a><a class="mobile-phone" href="tel:%s">Call %s</a></div>
</header>''' % (PHONE_TEL, PHONE_DISPLAY_EN, PHONE_TEL, PHONE_DISPLAY_EN)

EN_FOOTER = '''<footer class="site-footer">
  <div class="footer-top">
    <div class="footer-col footer-about"><p class="footer-kicker">SGLA LAW FIRM, Chengdu</p><p class="footer-name">Chengdu Tax Lawyer · Zeng Taiping</p><p class="review-note">This site is for general reference and does not constitute formal legal advice.</p></div>
    <div class="footer-col"><h2>Practice areas</h2><a href="/en/tax-audit/">Tax Audit Response</a><a href="/en/tax-dispute/">Tax Dispute Resolution</a><a href="/en/tax-crime-defense/">Tax-Related Criminal Defense</a><a href="/en/tax-compliance/">Corporate Tax Compliance &amp; Planning</a><a href="/en/cross-border-tax/">Cross-Border Tax Compliance</a></div>
    <div class="footer-col"><h2>About</h2><a href="/en/lawyer/">Attorney Zeng Taiping</a><a href="/en/referral/">Co-Counsel Cooperation</a><a href="/en/faq/">FAQ</a><a href="/en/contact/">Contact &amp; Appointment</a><a href="/en/privacy/">Privacy Policy</a></div>
    <div class="footer-col"><h2>Articles</h2><p class="footer-note">Professional articles are published in Chinese.</p><a href="/blog/" lang="zh-CN">Read articles (中文)</a></div>
    <div class="footer-col"><h2>Contact</h2><p>License no.: %s</p><p>%s</p><a href="tel:%s">Call %s</a><a href="mailto:%s">%s</a></div>
  </div>
  <div class="footer-bottom"><span>© Chengdu Tax Lawyer · %s · <a class="lang-link" href="%%ZH_HOME%%" lang="zh-CN">中文版</a></span></div>
</footer>
<div class="mobile-action-bar" aria-label="Quick actions"><a href="tel:%s" style="color:#fff!important;font-weight:700!important"><span aria-hidden="true">☎</span>Call</a><a href="/en/contact/#wechat-contact" style="color:#fff!important;font-weight:700!important"><span aria-hidden="true">✚</span>WeChat</a><a href="/en/contact/" style="background:#7a4f20!important;color:#fff!important;font-weight:700!important"><span aria-hidden="true">▣</span>Book Now</a></div>
''' % (LICENSE, ADDRESS, PHONE_TEL, PHONE_DISPLAY_EN, EMAIL, EMAIL, FIRM_EN, PHONE_TEL)

CMS_CATEGORIES = ['稽查应对', '争议救济', '刑事风险', '合规实务', '实务观察']

def _area_of(a):
    """文章主领域中文名（内置文章用 area 字段，后台文章用 category 或 slug 兜底）。"""
    return (a.get('area') or '').strip() or article_area(a)

def _type_of(a):
    return (a.get('article_type') or '').strip() or article_type(a)

def article_row_html(a):
    """单条文章列表项（带领域/类型 data 属性，供专栏前端筛选）。日期由 build.py 生成。"""
    date = a.get('date', '') or ''
    date_txt = fmt_date(date) if re.match(r'^\d{4}-\d{2}-\d{2}', date) else date
    area = _area_of(a)
    area_key = AREAS.get(area, {}).get('key', '')
    typ = _type_of(a)
    return ('<a class="post-row" data-area="%s" data-type="%s" href="/blog/%s/"><time datetime="%s">%s</time>'
            '<div><h3>%s</h3><p>%s</p></div></a>' % (
                html.escape(area_key, quote=True), html.escape(typ, quote=True),
                html.escape(a.get('slug', ''), quote=True), html.escape(date, quote=True),
                html.escape(date_txt), html.escape(a.get('title', '')),
                html.escape(a.get('summary', ''))))

BUILTIN_SUMMARIES = {
    'tax-audit-notice-first-step': '检查启动先核查主体与文书并留痕，厘清四个阶段可介入节点、书面说明的证据属性与复议前置适用范围。',
    'virtual-invoice-criminal-risk': '结合法释〔2024〕4号，梳理虚开增值税专用发票的主观故意与客观行为认定标准。',
    'reconsideration-or-litigation': '税务处理决定与处罚决定的救济路径区别——复议前置与直接诉讼的识别与期限。',
}

def all_blog_articles():
    """内置文章 + 后台文章，统一成一篇文章列表，按日期倒序。"""
    rows = []
    for rel, meta in PAGES.items():
        m = re.match(r'^/blog/([^/]+)/$', rel)
        if not m or meta.get('body') is not None:
            continue  # 只取内置三篇（用 frag），跳过后台注入的动态页（正文已在 CMS_ARTICLES，避免重复）
        slug = m.group(1)
        rows.append({
            'slug': slug, 'title': meta.get('h1', ''),
            'summary': BUILTIN_SUMMARIES.get(slug, ''),
            'date': meta.get('date', ''), 'area': meta.get('area', ''),
            'article_type': meta.get('article_type', ''), 'builtin': True,
        })
    for a in CMS_ARTICLES:
        rows.append(dict(a, builtin=False))
    rows.sort(key=lambda x: (x.get('date', '') or ''), reverse=True)
    return rows

def home_featured_slug():
    """首页「精选专题」文章 slug。

    优先级：后台文章勾选「设为首页精选专题」（多篇勾选时按日期最新的一篇生效，
    换精选无需手动取消旧文）> HOME_FEATURED_SLUG（内置文章兜底）。
    """
    rows = all_blog_articles()
    flagged = [a for a in rows if str(a.get('featured', '')).strip().lower() in ('true', '1', 'yes', 'on')]
    if flagged:
        flagged.sort(key=lambda x: (x.get('date', '') or ''), reverse=True)
        return flagged[0]['slug']
    return HOME_FEATURED_SLUG

def latest_articles_html():
    """首页文章模块：1 篇重点推荐文章 + 3 篇最新文章，构建时自动取，避免首页写死与专栏脱节。

    重点推荐由 home_featured_slug() 决定（后台勾选优先，内置文章可改 HOME_FEATURED_SLUG），
    其余按日期倒序补齐最新，总数控制在 4 条以内，与首页版式匹配。
    """
    rows = all_blog_articles()
    if not rows:
        return '<p class="post-empty">文章正在整理中，稍后按领域陆续发布。如需就具体问题分析，请先查看常见问题或预约咨询。</p>'
    featured_slug = home_featured_slug()
    featured = next((a for a in rows if a.get('slug') == featured_slug), None)
    rest = [a for a in rows if not featured or a.get('slug') != featured_slug]
    picked = ([featured] if featured else []) + rest[:3]
    out = []
    for i, a in enumerate(picked):
        row = article_row_html(a)
        if i == 0:
            row = row.replace('class="post-row"', 'class="post-row is-featured"', 1)
        out.append(row)
    return '\n    '.join(out)

def latest_articles_hd_html():
    """首页设计稿版文章模块：1 深色精选卡 + 3 条最新文章，真实文章自动同步。

    精选卡由 home_featured_slug() 指定（后台勾选优先，内置文章改 HOME_FEATURED_SLUG），
    标签与摘要随所选文章的业务领域自动适配；其余按日期倒序补齐最新。
    """
    rows = all_blog_articles()
    if not rows:
        return '<p class="notice">文章正在整理中，稍后按领域陆续发布。</p>'
    featured_slug = home_featured_slug()
    featured = next((a for a in rows if a.get('slug') == featured_slug), None)
    rest = [a for a in rows if not featured or a.get('slug') != featured_slug]
    out = []
    if featured:
        summ = featured.get('summary') or BUILTIN_SUMMARIES.get(featured['slug'], '')
        area_short = AREAS.get(_area_of(featured), {}).get('short', '税务法律')
        out.append('<a class="featured-article" href="/blog/%s/">'
                   '<div><span class="tag">精选专题 · %s</span><h3>%s</h3><p>%s</p></div>'
                   '<span class="text-link" style="color:#e4c8a8">阅读专业文章　→</span></a>' % (
                       html.escape(featured['slug'], quote=True), html.escape(area_short),
                       html.escape(featured.get('title', '')), html.escape(summ)))
    # 列表展示最新 3 篇真实文章（与精选卡视角不同，首页常见做法）；不足 3 篇时按实际数量展示，不造假。
    list_rows = (rest if len(rest) >= 3 else rows)[:3]
    items = []
    for a in list_rows:
        area = _area_of(a)
        date_txt = fmt_date(a.get('date', ''))
        items.append('<a class="article-item" href="/blog/%s/"><time>%s</time><div><h3>%s</h3><span>%s →</span></div></a>' % (
            html.escape(a['slug'], quote=True), html.escape(date_txt),
            html.escape(a.get('title', '')), html.escape(area)))
    out.append('<div class="article-list">%s</div>' % '\n      '.join(items))
    return '\n      '.join(out)

# 英文首页文章模块：与中文版同版式，标题/摘要用英文（站内文章为中文，明确标注 Chinese）。
EN_ARTICLE_META = {
    'tax-audit-notice-first-step': (
        'After receiving a tax inspection notice: how should a company respond? (Chinese)',
        'Verification and record-keeping at the outset, intervention points across four stages, and the scope of reconsideration prerequisites.',
        'Tax audit'),
    'virtual-invoice-criminal-risk': (
        'Criminal exposure from falsified VAT invoices (Chinese)',
        'Decision boundaries under Judicial Interpretation No. 4 (2024) and invoicing process risk.',
        'Criminal defense'),
    'reconsideration-or-litigation': (
        'Reconsideration or litigation after a tax dispute (Chinese)',
        'Reconsideration as a prerequisite, direct actions for penalties, and the different deadlines.',
        'Tax dispute'),
}

def latest_articles_hd_en_html():
    """英文首页设计稿版文章模块：1 深色精选卡 + 3 条最新文章，英文标注。"""
    rows = all_blog_articles()
    if not rows:
        return '<p class="notice">Articles are being prepared and will be published by practice area.</p>'
    featured_slug = home_featured_slug()
    featured = next((a for a in rows if a.get('slug') == featured_slug), None)
    rest = [a for a in rows if not featured or a.get('slug') != featured_slug]

    def en_meta(a):
        return EN_ARTICLE_META.get(a.get('slug'), (a.get('title', '') + ' (Chinese)', a.get('summary', ''), 'Tax law'))

    out = []
    if featured:
        t, s, area_en = en_meta(featured)
        out.append('<a class="featured-article" href="/blog/%s/">'
                   '<div><span class="tag">Featured · %s</span><h3>%s</h3><p>%s</p></div>'
                   '<span class="text-link" style="color:#e4c8a8">Read the article　→</span></a>' % (
                       html.escape(featured['slug'], quote=True), html.escape(area_en),
                       html.escape(t), html.escape(s)))
    list_rows = (rest if len(rest) >= 3 else rows)[:3]
    items = []
    for a in list_rows:
        t, _, area = en_meta(a)
        date_txt = a.get('date', '')
        items.append('<a class="article-item" href="/blog/%s/"><time>%s</time><div><h3>%s</h3><span>%s →</span></div></a>' % (
            html.escape(a['slug'], quote=True), html.escape(date_txt), html.escape(t), html.escape(area)))
    out.append('<div class="article-list">%s</div>' % '\n      '.join(items))
    return '\n      '.join(out)

def blog_feed_html():
    """律师专栏统一信息流：一个列表，含全部文章，带领域/类型筛选属性。"""
    rows = all_blog_articles()
    if not rows:
        return '<p class="post-empty">文章正在整理中，稍后按领域陆续发布。如需就具体问题分析，请先查看常见问题或预约咨询。</p>'
    return '\n    '.join(article_row_html(a) for a in rows)

def service_related_block(area_name, is_en=False):
    """服务页「推荐文章」：按主领域（含关联领域）从后台文章生成卡片，最多 4 张。
    后台预留端口：编辑在后台把文章「主业务领域」选为本领域，文章即自动出现在此处。
    无文章时用稳定的站内入口补齐，绝不生成尚未发布的文章死链。
    """
    area_key = AREAS.get(area_name, {}).get('key', '')
    area_label = '跨境税务' if area_name == '跨境税务合规' else area_name
    matched = []
    for a in CMS_ARTICLES:
        primary = article_area(a)
        related = normalize_area(a.get('related_area', ''))
        if primary == area_name or related == area_name:
            matched.append(a)
    matched.sort(key=lambda x: (x.get('date', '') or ''), reverse=True)
    cards = []
    for a in matched[:4]:
        cards.append('<a class="related-card" href="/blog/%s/"><h3>%s</h3><p>%s</p></a>' % (
            html.escape(a.get('slug', ''), quote=True), html.escape(a.get('title', '')),
            html.escape(a.get('summary', ''))))
    # 不足 4 张时，用专栏该领域筛选锚点、常见问题补齐（均为稳定页面，非死链）。
    # V38.1：不再补「预约咨询」卡片——服务页下方已有独立的「预约咨询 / 电话」行动区，
    # 卡片与按钮并存会造成同屏重复，故去掉卡片，只保留一次明确入口。
    fallback = ([] if is_en else [
        ('/blog/#f-%s' % area_key, '律师专栏 · %s' % area_label,
         '按领域浏览该方向已发布的实务文章与分析。'),
        ('/faq/', '常见问题', '先看高频问题与简要结论，再决定是否深入阅读。'),
    ])
    for href, title, desc in fallback:
        if len(cards) >= 4:
            break
        cards.append('<a class="related-card" href="%s"><h3>%s</h3><p>%s</p></a>' % (
            html.escape(href, quote=True), html.escape(title), html.escape(desc)))
    if is_en and not cards:
        # V38.1：不再补「Book a consultation」卡片——下方独立行动区已有同名按钮，
        # 卡片与按钮并存造成同屏重复；改用律师介绍与常见问题两张稳定入口补齐。
        cards.append('<a class="related-card" href="/en/faq/"><h3>Frequently asked questions</h3>'
                     '<p>Short answers on audits, disputes and criminal exposure.</p></a>')
        cards.append('<a class="related-card" href="/en/lawyer/"><h3>The lawyer</h3>'
                     '<p>Qualifications and representative matters of Zeng Taiping.</p></a>')
    return '\n    '.join(cards)

def cases_block():
    """代表案例：四段式卡片（案件背景 / 核心争议 / 律师工作 / 专业价值）+ 标签 + 对应服务页链接。"""
    out = []
    for c in CASES:
        tags = ''.join('<span class="case-tag">%s</span>' % html.escape(t) for t in c['tags'])
        out.append(
            '<section class="case-card" id="case-%s">'
            '<div class="case-head"><span class="case-no">%s</span>'
            '<h2>%s</h2></div>'
            '<p class="case-tags">%s</p>'
            '<dl class="case-body">'
            '<dt>案件背景</dt><dd>%s</dd>'
            '<dt>核心争议</dt><dd>%s</dd>'
            '<dt>律师工作</dt><dd>%s</dd>'
            '<dt>专业价值</dt><dd>%s</dd>'
            '</dl>'
            '<p class="case-link">相关服务：<a href="%s">%s →</a></p>'
            '</section>' % (
                html.escape(c['no']), html.escape(c['no']), html.escape(c['title']),
                tags, html.escape(c['background']), html.escape(c['dispute']),
                html.escape(c['work']), html.escape(c['value']),
                html.escape(c['service'], quote=True), html.escape(c['service_name'])))
    return '\n'.join(out)

def cms_rows_by_category(articles, category):
    """只返回 <a class="post-row"> 行，用于注入已有栏目的 post-list。"""
    items = [a for a in articles if (a.get('category', '') or '').strip() == category]
    items.sort(key=lambda a: a.get('date', ''), reverse=True)
    return '\n    '.join(article_row_html(a) for a in items)

def cms_other_block(articles):
    """栏目字段为空或填了其他值时的兜底区块；没有则返回空串。"""
    others = [a for a in articles if (a.get('category', '') or '').strip() not in CMS_CATEGORIES]
    if not others:
        return ''
    others.sort(key=lambda a: a.get('date', ''), reverse=True)
    return ('<h2 id="cat-other" style="margin-top:52px">其他</h2>\n'
            '  <div class="post-list">\n    %s\n  </div>' %
            '\n    '.join(article_row_html(a) for a in others))

def cms_articles_html(articles):
    """兼容旧占位符 {{CMS_ARTICLES}}：按栏目输出完整区块。"""
    if not articles:
        return ''
    blocks = []
    for g in CMS_CATEGORIES:
        rows = cms_rows_by_category(articles, g)
        if rows:
            blocks.append('<h2 style="margin-top:34px">%s</h2>\n  <div class="post-list">\n    %s\n  </div>' % (g, rows))
    other = cms_other_block(articles)
    if other:
        blocks.append(other)
    return '\n  '.join(blocks)

def alt_lang_url(rel, meta=None):
    """返回同一内容另一语言版本的 URL 路径（供 hreflang 与语言切换使用）。"""
    is_en = (meta or {}).get('lang') == 'en'
    if is_en:
        zh = rel[3:] if rel.startswith('/en') else rel
        return '/' if zh in ('', '/') else zh
    # 中文页：英文版首页 /en/，服务页 /en/<slug>/
    if rel == '/':
        return '/en/'
    if rel.lstrip('/').split('/')[0] in ('blog', 'admin', 'assets', 'api'):
        return ''  # 文章/后台等无英文对应页
    en_pages = {'/tax-audit/','/tax-dispute/','/tax-crime-defense/','/tax-compliance/',
                '/cross-border-tax/','/lawyer/','/referral/','/faq/','/contact/','/privacy/'}
    return '/en' + rel if rel in en_pages else ''

def webp_fallback(html_doc):
    """站内图片统一改用 JPEG：避免部分浏览器 / 离线预览无法解码 WebP 时出现破图。"""
    def repl(m):
        tag = m.group(0)
        return re.sub(r'src="(/assets/[A-Za-z0-9_./-]+)\.webp"', r'src="\1.jpg"', tag)
    return re.sub(r'<img\b[^>]*>', repl, html_doc)

def render(rel, meta):
    is_en = meta.get('lang') == 'en'
    if meta.get('body') is not None:
        body = meta['body']
    else:
        frag_path = os.path.join(FRAG, meta['frag'])
        with open(frag_path, encoding='utf-8') as f:
            body = f.read()
    if is_en:
        if rel in EN_SERVICE_FAQS:
            body = body.replace('{{FAQ_BLOCK}}', faq_html(EN_SERVICE_FAQS[rel], is_en=True))
        if rel == '/en/faq/':
            for group, anchor in [('audit','AUDIT'), ('dispute','DISPUTE'), ('crime','CRIME'),
                                  ('compliance','COMPLIANCE'), ('crossborder','CROSSBORDER'), ('coop','COOP')]:
                items = [(q,a) for g,q,a in EN_GLOBAL_FAQ if g == group]
                body = body.replace('{{FAQ_LIST_%s}}' % anchor, faq_html(items, anchor.lower(), is_en=True))
    else:
        if rel in SERVICE_FAQS:
            body = body.replace('{{FAQ_BLOCK}}', faq_html(SERVICE_FAQS[rel]))
        if rel == '/faq/':
            for group, anchor in [('稽查','audit'), ('争议','dispute'), ('刑事','crime'),
                                  ('企业合规','compliance'), ('跨境税务','crossborder'), ('合作方式','coop')]:
                items = [(q,a) for g,q,a in GLOBAL_FAQ if g == group]
                body = body.replace('{{FAQ_LIST_%s}}' % anchor.upper(), faq_html(items, anchor))
    # 代表案例区块（/cases/）
    if '{{CASES_BLOCK}}' in body:
        body = body.replace('{{CASES_BLOCK}}', cases_block())
    # 首页文章模块：1 篇重点 + 3 篇最新，构建时自动同步
    if '{{LATEST_ARTICLES}}' in body:
        body = body.replace('{{LATEST_ARTICLES}}', latest_articles_html())
    # 首页设计稿版文章模块（featured + article-list 版式），同样自动同步真实文章
    if '{{LATEST_ARTICLES_HD}}' in body:
        body = body.replace('{{LATEST_ARTICLES_HD}}', latest_articles_hd_html())
    # 英文首页设计稿版文章模块（英文标注）
    if '{{LATEST_ARTICLES_HD_EN}}' in body:
        body = body.replace('{{LATEST_ARTICLES_HD_EN}}', latest_articles_hd_en_html())
    # ---- 五领域内容重构：专栏统一信息流 + 服务页推荐文章（后台按领域挂载）----
    if '{{BLOG_FEED}}' in body:
        body = body.replace('{{BLOG_FEED}}', blog_feed_html())
    # 形如 {{RELATED_ARTICLES:税务稽查应对}} 的占位符，按领域从后台文章生成卡片
    for m in re.findall(r'\{\{RELATED_ARTICLES:([^}]+)\}\}', body):
        key = '{{RELATED_ARTICLES:%s}}' % m
        body = body.replace(key, service_related_block(m, is_en=is_en))
    if '{{CMS_ARTICLES' in body:
        for key, cat in [('{{CMS_ARTICLES_AUDIT}}', '稽查应对'),
                         ('{{CMS_ARTICLES_DISPUTE}}', '争议救济'),
                         ('{{CMS_ARTICLES_CRIME}}', '刑事风险'),
                         ('{{CMS_ARTICLES_COMPLIANCE}}', '合规实务')]:
            body = body.replace(key, cms_rows_by_category(CMS_ARTICLES, cat))
        # 第五个栏目「实务观察」为兜底板块：暂无文章时给一句说明，避免只剩一个空标题。
        _observe = cms_rows_by_category(CMS_ARTICLES, '实务观察')
        body = body.replace('{{CMS_ARTICLES_OBSERVE}}', _observe or (
            '<p class="post-empty">本栏目收录不属于上述四类、仍与涉税实务相关的文章。</p>'))
        body = body.replace('{{CMS_ARTICLES_OTHER_BLOCK}}', cms_other_block(CMS_ARTICLES))
        body = body.replace('{{CMS_ARTICLES}}', cms_articles_html(CMS_ARTICLES))
    body = body.replace('{{REVIEW_NOTE}}', REVIEW_NOTE)
    # FAQ 条数动态读取，避免首页数字与 FAQ 页失同步（报告 P0：18 条→实际 29 条）。
    body = body.replace('{{FAQ_COUNT}}', str(len(EN_GLOBAL_FAQ) if is_en else len(GLOBAL_FAQ)))
    # 发布日期一律由生成器给出；后台不再提供日期字段，也不会留下 {{DATE_TAG}} 占位符。
    date = meta.get('date') or datetime.date.today().isoformat()
    modified = meta.get('modified') or date
    body = body.replace('{{DATE_TAG}}', '<p class="post-meta">曾太平律师 · <time datetime="%s">%s</time> · 更新于 <time datetime="%s">%s</time></p>' % (
        date, fmt_date(date), modified, fmt_date(modified)))
    if '<h1' not in body:
        terms = [] if is_en else ['涉税刑事辩护','企业税务合规与筹划','涉税法律常见问题','跨境税务','同行合作',
                 '税务稽查应对','税务争议处理','税务稽查','税务争议','曾太平律师','律师介绍',
                 '律师专栏','联系与预约','隐私政策','税务行政复议','涉税事务']
        safe = html.escape(meta['h1'])
        for t in terms:
            safe = safe.replace(t, '<span class="nowrap">%s</span>' % t)
        body = '<div class="wrap page-h1-wrap"><h1 class="page-h1">%s</h1></div>\n' % safe + body
    canonical = BASE + ('' if rel == '/' else rel)
    og_url = canonical
    og_img = BASE + '/assets/' + meta['og']
    ld = json.dumps(jsonld_page(rel, meta), ensure_ascii=False, indent=2)
    # ---- 双语：hreflang、语言切换、页头页脚、og:site_name、html lang ----
    alt_path = alt_lang_url(rel, meta)
    if is_en:
        hreflang = '<link rel="alternate" hreflang="en" href="%s">\n' % canonical
        if alt_path:
            hreflang += '<link rel="alternate" hreflang="zh-CN" href="%s%s">\n' % (BASE, alt_path)
        hreflang += '<link rel="alternate" hreflang="x-default" href="%s/">\n' % BASE
        site_name = 'Chengdu Tax Lawyer'
        html_lang = 'en'
        header = EN_HEADER.replace('%ZH_HOME%', BASE + alt_path if alt_path else BASE + '/')
        footer = EN_FOOTER.replace('%ZH_HOME%', BASE + alt_path if alt_path else BASE + '/')
        crumb = en_breadcrumb(rel, meta)
        site_stats = '' if rel.startswith('/admin/') else '<script src="/assets/stats.js" defer></script>\n'
    else:
        hreflang = '<link rel="alternate" hreflang="zh-CN" href="%s">\n' % canonical
        if alt_path:
            hreflang += '<link rel="alternate" hreflang="en" href="%s%s">\n' % (BASE, alt_path)
        hreflang += '<link rel="alternate" hreflang="x-default" href="%s/">\n' % BASE
        site_name = '成都税务律师'
        html_lang = 'zh-CN'
        header = HEADER
        footer = FOOTER
        # 中文页在 header-actions 内插入 EN 切换链接（避免挤压主导航换行）
        # 有英文对应页时跳到对应页，否则回退英文首页
        if not rel.startswith('/admin'):
            _en_href = BASE + alt_path if alt_path else BASE + '/en/'
            header = header.replace('<div class="header-actions">',
                                    '<div class="header-actions"><a class="lang-link" href="%s" lang="en">EN</a>' % _en_href, 1)
            header = header.replace('%EN_HREF%', _en_href)
        else:
            header = header.replace('%EN_HREF%', BASE + '/en/')
        crumb = breadcrumb(rel, meta)
        site_stats = '' if rel.startswith('/admin/') else '<script src="/assets/stats.js" defer></script>\n'
    html_doc = '''<!DOCTYPE html>
<html lang="%s">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>%s</title>
<meta name="description" content="%s">
%s%s<link rel="canonical" href="%s">
<meta property="og:type" content="%s">
<meta property="og:site_name" content="%s">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:url" content="%s">
<meta property="og:image" content="%s">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="%s">
<meta name="twitter:description" content="%s">
<meta name="twitter:image" content="%s">
<link rel="stylesheet" href="/assets/style.css?v=43">
<style>
/* 手机端关键样式内联：即使外部 CSS 缓存失效也生效 */
html,body{max-width:100%%!important;overflow-x:hidden!important}
img{max-width:100%%!important;height:auto}
body[data-path^="/en"] h1,body[data-path^="/en"] h2,body[data-path^="/en"] h3,body[data-path^="/en"] p,body[data-path^="/en"] dd,body[data-path^="/en"] a{overflow-wrap:break-word!important;word-break:break-word}
.hero-editorial-main{white-space:normal!important;overflow-wrap:break-word!important}
@media(max-width:1000px){
  .header-actions{display:flex!important;margin-left:14px!important;gap:0!important}
  .header-actions .header-phone,.header-actions .header-cta,.header-actions .btn{display:none!important}
  .menu-toggle{margin-left:auto!important;border-color:var(--ink)!important;background:rgba(255,255,255,.55)!important;flex:0 0 46px!important;width:46px!important}
  .menu-toggle span{height:3px!important;background:var(--ink)!important;margin:5px 0!important}
  body[data-path^="/en"] .brand{flex-shrink:1!important;min-width:0!important}
  body[data-path^="/en"] .brand-cn{font-size:15px!important;letter-spacing:0!important}
  body[data-path^="/en"] .brand-en{font-size:7.5px!important;letter-spacing:.12em!important}
  body[data-path^="/en"] .header-inner{gap:8px!important}
  body[data-path^="/en"] .header-actions{flex-shrink:0!important}
}
@media(max-width:360px){
  body[data-path^="/en"] .brand-cn{font-size:13.5px!important}
  body[data-path^="/en"] .brand-en{font-size:7px!important}
}
@media(max-width:760px){
  .mobile-action-bar a:last-child{background:#7a4f20!important;color:#fff!important;font-weight:700!important}
}
</style>
<script type="application/ld+json">
%s
</script>
</head>
<body data-path="%s">
%s
%s
<main id="main">
%s
</main>
%s
<script src="/assets/main.js?v=47" defer></script>
%s</body>
</html>
''' % (html_lang, html.escape(meta['title']), html.escape(meta['desc']),
       ('<meta name="robots" content="noindex,nofollow">\n' if rel.startswith('/admin') else ''), hreflang, canonical,
       'article' if meta.get('date') else 'website', site_name, html.escape(meta['title']),
       html.escape(meta['desc']), og_url, og_img, html.escape(meta['title']),
       html.escape(meta['desc']), og_img, ld, rel, header, crumb, body, footer, site_stats)
    # V41 首页设计稿视觉：中英文首页加载 home-design.css（.hd 作用域，不影响其它页面）。
    if rel in ('/', '/en/'):
        html_doc = html_doc.replace(
            '<link rel="stylesheet" href="/assets/style.css?v=43">',
            '<link rel="stylesheet" href="/assets/style.css?v=43">\n<link rel="stylesheet" href="/assets/home-design.css?v=2">', 1)
    html_doc = webp_fallback(html_doc)
    out_dir = os.path.join(DIST, rel.strip('/'))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html_doc)
    return html_doc

def fmt_date(s):
    try:
        y, m, d = str(s)[:10].split('-')
        return '%s年%d月%d日' % (y, int(m), int(d))
    except Exception:
        return str(s) or ''

def parse_frontmatter(text):
    """解析 Decap CMS 写出的 YAML frontmatter（仅支持简单 key: value）。"""
    meta, body = {}, text
    if text.startswith('---'):
        end = text.find('\n---', 3)
        if end != -1:
            head = text[3:end].strip()
            body = text[end + 4:].lstrip('\n')
            for line in head.splitlines():
                if ':' not in line: continue
                k, v = line.split(':', 1)
                v = v.strip().strip('"').strip("'")
                if k.strip() == 'date':
                    v = v[:10]
                meta[k.strip()] = v
    return meta, body

# 图片语法：允许文件名里出现一层括号（后台上传的中文文件名常带 (1)、(2)）。
IMG_PATTERN = r'!\[([^\]]*)\]\(\s*((?:[^()]|\([^()]*\))+)\s*\)'

def _norm_img_src(src):
    """把后台插图的多种写法统一成站内可直接访问的地址。

    后台图片可能落成 /assets/uploads/x.png，也可能落成
    src/assets/uploads/x.png、../../src/assets/uploads/x.png，甚至只写文件名。
    这些相对写法在 /blog/<短名>/ 页面下都会 404，这里一律改写为
    /assets/uploads/文件名，保证图片发布后能显示。
    """
    s = html.unescape(str(src or '')).strip()
    if s.startswith('<') and s.endswith('>'):
        s = s[1:-1]
    s = s.strip()
    # 图片地址可能带 Markdown 标题：![alt](表1.png "滞纳金抗辩程序图")。
    # 旧实现先 strip 引号再剥标题，闭合引号被吃掉后正则失效，标题被当成文件名，
    # 结果是「图片缺失：表1.png &quot;滞纳金抗辩程序图」。这里改为按图片扩展名截断，
    # 扩展名之后的标题/尺寸说明一律丢弃。
    m_ext = re.search(r'\.(png|jpe?g|webp|gif|svg|avif)(?=$|[\s?"\'#])', s, re.I)
    if m_ext:
        s = s[:m_ext.end()]
    else:
        s = re.sub(r'\s+(["\']).*?\1?\s*$', '', s).strip().strip('\'"')
    s = s.replace('\\', '/')
    s = urllib.parse.unquote(s)
    if not s or s.startswith('data:'):
        return s
    low = s.lower()
    idx = low.find('assets/uploads/')
    if idx != -1:
        name = s[idx + len('assets/uploads/'):].split('?')[0].split('#')[0]
        return '/assets/uploads/' + name
    if s.startswith('/') or s.startswith('http://') or s.startswith('https://'):
        return s
    if re.search(r'\.(png|jpe?g|webp|gif|svg|avif)$', low.split('?')[0]):
        return '/assets/uploads/' + s.split('/')[-1]
    return s


def normalize_raw_img(text):
    """正文里若混入 HTML <img> 标签，转成 Markdown 图片语法，避免被转义成文字。"""
    def rep(m):
        tag = m.group(0)
        src = re.search(r'src\s*=\s*["\']([^"\']+)["\']', tag, re.I)
        if not src:
            return ''
        alt = re.search(r'alt\s*=\s*["\']([^"\']*)["\']', tag, re.I)
        return '![%s](%s)' % (alt.group(1) if alt else '', src.group(1))
    return re.sub(r'<img\b[^>]*>', rep, text or '', flags=re.I)


def md_to_html(text):
    """极简 Markdown 渲染：标题/段落/列表/引用/加粗/链接/代码/图片/视频嵌入。
    仅用于本站后台写作，避免引入第三方依赖。

    段落以空行为界；同一段落内的单个换行输出 <br>，
    这样无论后台用的是回车分段还是软换行，正文都不会被并成一大段。
    """
    lines = text.splitlines()
    out, i, n = [], 0, len(lines)

    def inline(s):
        imgs = []

        def stash(m):
            imgs.append('<img src="%s" alt="%s" loading="lazy" '
                        'style="max-width:100%%;height:auto;display:block;margin:22px auto">' % (
                            html.escape(_norm_img_src(m.group(2)), quote=True),
                            html.escape(m.group(1), quote=True)))
            return '\x00%d\x00' % (len(imgs) - 1)

        # 图片必须先占位，否则 ![alt](src) 会被当成普通链接渲染成文字。
        s = re.sub(IMG_PATTERN, stash, s)
        s = html.escape(s)
        # 后台为了避免把「\#关键词」当成标题，会写成 \#；渲染时还原成普通 #。
        s = re.sub(r'\\#', '#', s)
        s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
        # 小字标记与删除线（[[small]] 由后台「小字」提示使用）
        s = re.sub(r'\[\[small\]\](.*?)\[\[/small\]\]', r'<small>\1</small>', s)
        s = re.sub(r'~~([^~]+)~~', r'<del>\1</del>', s)
        s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
        # 斜体：后台工具栏 I 写入 *文字*；旧版只处理 **粗体**，导致免责声明的星号原样显示。
        s = re.sub(r'(?<!\*)\*([^*\n]+)\*(?!\*)', r'<em>\1</em>', s)
        s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2" rel="noopener">\1</a>', s)
        s = re.sub(r'\x00(\d+)\x00', lambda m: imgs[int(m.group(1))], s)
        return s

    while i < n:
        ln = lines[i].rstrip()
        if not ln.strip():
            i += 1; continue
        # 单独一行的斜线/竖线等残留符号：后台误粘或编辑器自动补齐的，直接丢弃。
        if re.fullmatch(r'[\s/／\\|·]{1,8}', ln):
            i += 1; continue
        if 'player.bilibili.com' in ln or 'v.qq.com/iframe' in ln:
            m = re.search(r'src="([^"]+)"', ln)
            if m:
                out.append('<div class="video-embed"><iframe src="%s" title="视频" loading="lazy" '
                           'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" '
                           'allowfullscreen referrerpolicy="no-referrer-when-downgrade"></iframe></div>' % html.escape(m.group(1), quote=True))
                i += 1; continue
        m_img = re.match(r'^\s*' + IMG_PATTERN + r'\s*$', ln)
        if m_img:
            out.append('<p>%s</p>' % inline(m_img.group(0).strip()))
            i += 1; continue
        if re.fullmatch(r'\s*([-*_])\s*\1\s*\1[\s\-*_]*', ln):
            out.append('<hr>')
            i += 1; continue
        m = re.match(r'^(#{1,6})\s+(.*)', ln)
        if m:
            n_hash = len(m.group(1))
            content = inline(m.group(2))
            if n_hash >= 6:
                # 后台工具栏的 H6 即为「小字」：免责声明等小号字用 ######，输出细体小字段落。
                out.append('<p class="fineprint">%s</p>' % content)
            else:
                lvl = max(2, n_hash)  # 单个 # 也降为 h2，避免与页面 h1 重复
                out.append('<h%d>%s</h%d>' % (lvl, content, lvl))
            i += 1; continue
        if ln.lstrip().startswith('>'):
            out.append('<blockquote><p>%s</p></blockquote>' % inline(ln.lstrip()[1:].strip())); i += 1; continue
        if re.match(r'^\s*([-*]|\d+\.)\s+', ln):
            ordered = bool(re.match(r'^\s*\d+\.\s+', ln))
            items = []
            while i < n and re.match(r'^\s*([-*]|\d+\.)\s+', lines[i]):
                items.append(re.sub(r'^\s*([-*]|\d+\.)\s+', '', lines[i]).strip())
                i += 1
            tag = 'ol' if ordered else 'ul'
            out.append('<%s>%s</%s>' % (tag, ''.join('<li>%s</li>' % inline(x) for x in items), tag)); continue
        para = [ln]
        i += 1
        while i < n and lines[i].strip() \
                and not re.match(r'^(#{1,6})\s', lines[i]) \
                and not re.match(r'^\s*([-*]|\d+\.)\s+', lines[i]) \
                and not lines[i].lstrip().startswith('>') \
                and not re.match(r'^\s*' + IMG_PATTERN + r'\s*$', lines[i]) \
                and 'player.bilibili.com' not in lines[i] and 'v.qq.com/iframe' not in lines[i]:
            para.append(lines[i].rstrip()); i += 1
        out.append('<p>%s</p>' % '<br>'.join(inline(x) for x in para))
    return '\n'.join(out)

# 中文常用字 → 拼音首字母映射（覆盖涉税法律文章高频用字）。
# 仅用于在"没有填英文短名"时兜底生成可读、可搜索的 URL，
# 不追求完备——后台正常填写 slug 字段时不会走到这里。
_PINYIN_HEAD = {
    '一': 'yi', '二': 'er', '三': 'san', '四': 'si', '五': 'wu', '六': 'liu', '七': 'qi',
    '八': 'ba', '九': 'jiu', '十': 'shi', '年': 'nian', '月': 'yue', '日': 'ri',
    '税': 'shui', '务': 'wu', '法': 'fa', '律': 'lv', '律': 'lv', '师': 'shi',
    '稽': 'ji', '查': 'cha', '应': 'ying', '对': 'dui', '争': 'zheng', '议': 'yi',
    '刑': 'xing', '事': 'shi', '犯': 'fan', '罪': 'zui', '合': 'he', '规': 'gui',
    '企': 'qi', '业': 'ye', '股': 'gu', '东': 'dong', '财': 'cai', '务': 'wu',
    '收': 'shou', '到': 'dao', '通': 'tong', '知': 'zhi', '书': 'shu', '件': 'jian',
    '处': 'chu', '理': 'li', '决': 'jue', '定': 'ding', '行': 'xing', '政': 'zheng',
    '诉': 'su', '讼': 'song', '复': 'fu', '议': 'yi', '申': 'shen', '辩': 'bian',
    '证': 'zheng', '据': 'ju', '风': 'feng', '险': 'xian', '防': 'fang', '范': 'fan',
    '虚': 'xu', '开': 'kai', '发': 'fa', '票': 'piao', '进': 'jin', '口': 'kou',
    '逃': 'tao', '骗': 'pian', '取': 'qu', '退': 'tui', '及': 'ji', '与': 'yu',
    '如': 'ru', '何': 'he', '怎': 'zen', '么': 'me', '什么': 'shenme', '的': 'de',
    '是': 'shi', '在': 'zai', '有': 'you', '和': 'he', '与': 'yu', '中': 'zhong',
    '国': 'guo', '内': 'nei', '外': 'wai', '转': 'zhuan', '让': 'rang', '股': 'gu',
    '票': 'piao', '据': 'ju', '流': 'liu', '程': 'cheng', '缴': 'jiao', '纳': 'na',
    '扣': 'kou', '缴': 'jiao', '款': 'kuan', '处': 'chu', '罚': 'fa', '金': 'jin',
    '追': 'zhui', '征': 'zheng', '期': 'qi', '限': 'xian', '时': 'shi', '间': 'jian',
    '意': 'yi', '义': 'yi', '关': 'guan', '系': 'xi', '影': 'ying', '响': 'xiang',
    '问': 'wen', '题': 'ti', '案': 'an', '例': 'li', '解': 'jie', '释': 'shi',
    '识': 'shi', '别': 'bie', '认': 'ren', '定': 'ding', '边': 'bian', '界': 'jie',
    '责': 'ze', '任': 'ren', '义': 'yi', '务': 'wu', '权': 'quan', '利': 'li',
    '救': 'jiu', '济': 'ji', '合': 'he', '作': 'zuo', '方': 'fang', '式': 'shi',
    '同': 'tong', '行': 'hang', '介': 'jie', '绍': 'shao', '联': 'lian', '系': 'xi',
    '预': 'yu', '约': 'yue', '咨': 'zi', '询': 'xun', '电': 'dian', '话': 'hua',
    '微': 'wei', '信': 'xin', '常': 'chang', '见': 'jian', '问': 'wen', '题': 'ti',
    '优': 'you', '先': 'xian', '协': 'xie', '助': 'zhu', '能': 'neng', '力': 'li',
    '资': 'zi', '质': 'zhi', '选': 'xuan', '择': 'ze', '建': 'jian', '议': 'yi',
    '专': 'zhuan', '业': 'ye', '服': 'fu', '务': 'wu', '项': 'xiang', '目': 'mu',
    '须': 'xu', '知': 'zhi', '概': 'gai', '况': 'kuang', '流': 'liu', '程': 'cheng',
    '步': 'bu', '骤': 'zho', '顺': 'shun', '序': 'xu', '材': 'cai', '料': 'liao',
    '准': 'zhun', '备': 'bei', '检': 'jian', '查': 'cha', '范': 'fan', '围': 'wei',
    '交': 'jiao', '流': 'liu', '沟': 'gou', '通': 'tong', '窗': 'chuang', '口': 'kou',
    '内': 'nei', '部': 'bu', '预': 'yu', '案': 'an', '同': 'tong', '步': 'bu',
    '核': 'he', '对': 'dui', '账': 'zhang', '册': 'ce', '账': 'zhang', '簿': 'bu',
    '主': 'zhu', '管': 'guan', '税': 'shui', '务': 'wu', '所': 'suo', '法': 'fa',
    '定': 'ding', '义': 'yi', '抵': 'di', '消': 'xiao', '纳': 'na', '税': 'shui',
    '基': 'ji', '础': 'chu', '计': 'ji', '税': 'shui', '依': 'yi', '据': 'ju',
    '程': 'cheng', '序': 'xu', '问': 'wen', '题': 'ti', '组': 'zu', '织': 'zhi',
    '证': 'zheng', '据': 'ju', '适': 'shi', '用': 'yong', '条': 'tiao', '件': 'jian',
    '成': 'cheng', '立': 'li', '口': 'kou', '径': 'jing', '当': 'dang', '前': 'qian',
    '流': 'liu', '行': 'xing', '规': 'gui', '定': 'ding', '有': 'you', '限': 'xian',
    '公': 'gong', '司': 'si', '个': 'ge', '人': 'ren', '董': 'dong', '事': 'shi',
    '高': 'gao', '管': 'guan', '财': 'cai', '务': 'wu', '人': 'ren', '员': 'yuan',
    '自': 'zi', '然': 'ran', '人': 'ren', '法': 'fa', '定': 'ding', '代': 'dai',
    '表': 'biao', '人': 'ren', '交': 'jiao', '往': 'wang', '关': 'guan', '系': 'xi',
    '主': 'zhu', '要': 'yao', '内': 'nei', '容': 'rong', '原': 'yuan', '因': 'yin',
    '构': 'gou', '成': 'cheng', '后': 'hou', '果': 'guo', '影': 'ying', '响': 'xiang',
    '措': 'cuo', '施': 'shi', '建': 'jian', '议': 'yi', '注': 'zhu', '意': 'yi',
    '事': 'shi', '项': 'xiang', '须': 'xu', '遵': 'zun', '守': 'shou', '现': 'xian',
    '行': 'xing', '有': 'you', '效': 'xiao', '法': 'fa', '律': 'lv', '法': 'fa',
    '规': 'gui', '及': 'ji', '具': 'ju', '体': 'ti', '文': 'wen', '书': 'shu',
    '载': 'zai', '明': 'ming', '为': 'wei', '准': 'zhun', '本': 'ben', '站': 'zhan',
    '仅': 'jin', '供': 'gong', '参': 'can', '考': 'kao', '不': 'bu', '构': 'gou',
    '正': 'zheng', '式': 'shi', '意': 'yi', '见': 'jian', '咨': 'zi', '询': 'xun',
    '受': 'shou', '委': 'wei', '托': 'tuo', '免': 'mian', '费': 'fei', '第': 'di',
    '一': 'yi', '二': 'er', '三': 'san', '四': 'si', '五': 'wu', '六': 'liu',
}

def slugify_ascii(text):
    """把任意文本（中文/英文/符号）转成纯小写字母数字连字符的安全短名。

    中文按常用字 → 拼音首音节映射转写，无法映射的字统一记为 'zh'。
    例：'税务稽查应对指引' -> 'shui-wu-ji-cha-ying-dui-zhi-dao'
    """
    s = (text or '').strip().lower()
    out = []
    for ch in s:
        if ch.isascii() and ch.isalnum():
            out.append(ch)
        elif ch in _PINYIN_HEAD:
            out.append(_PINYIN_HEAD[ch])
        elif '一' <= ch <= '鿿':
            out.append('zh')
        elif ch in ' -_':
            out.append('-')
        # 其他符号（标点、全角符号等）直接丢弃
    slug = re.sub(r'-+', '-', ''.join(out)).strip('-')
    return slug

def article_slug(meta, filename):
    """决定文章最终 URL 短名（用于 /blog/<slug>/）。

    优先级：
    1. front matter 里的 slug 字段（后台可显式指定，最可控）
    2. 文件名去掉日期前缀后的部分
    3. 标题的中文音译占位 + 日期
    任何一种结果若不合法，回退到日期 + 短哈希，保证文章不会"凭空消失"。
    """
    date = (meta.get('date') or '')[:10]
    explicit = (meta.get('slug') or '').strip()
    candidates = []
    if explicit:
        candidates.append(explicit)
    fn = filename[:-3] if filename.endswith('.md') else filename
    fn = re.sub(r'^\d{4}-\d{2}-\d{2}-', '', fn)
    if fn:
        candidates.append(fn)
    title = meta.get('title', '')
    if title:
        candidates.append(slugify_ascii(title))
    for c in candidates:
        s = re.sub(r'-+', '-', c.strip().lower()).strip('-')
        if s and re.match(r'^[a-z0-9][a-z0-9-]*$', s):
            return s
    # 兜底：日期 + 内容哈希，保证每篇文章都有唯一可访问地址
    h = hashlib.md5((filename + title).encode('utf-8')).hexdigest()[:8]
    return '%s-%s' % (date or 'post', h)

def derive_date(meta, filename, path):
    """发布日期自动生成：frontmatter → 文件名日期前缀 → 文件修改时间 → 今天。"""
    raw = (meta.get('date') or '').strip()
    if re.match(r'^\d{4}-\d{2}-\d{2}', raw):
        return raw[:10]
    m = re.match(r'^(\d{4}-\d{2}-\d{2})-', filename)
    if m:
        return m.group(1)
    try:
        return datetime.datetime.fromtimestamp(os.path.getmtime(path)).date().isoformat()
    except Exception:
        return datetime.date.today().isoformat()

FIELD_LABEL_RE = re.compile(r'^(网址短名|网址|短名|栏目|发布日期|发布时间|封面图|标签)')
# 带括号提示的字段名，例如「摘要（约 50 字）：…」「标题（建议不超过 26 字）：…」。
# 单独一个「摘要：」不算字段名——那可能是文章自己的摘要段落，必须保留。
FIELD_HINT_RE = re.compile(r'^(摘要|标题|正文|内容)\s*[（(]')

def sanitize_cms_body(text, slug='', title=''):
    """清除误粘进正文的后台字段名与遗留占位符，同时**保留空行**。

    空行是段落分隔符：旧版把空行一并删掉，正文会被合并成一整段
    （表现为「发布后不分段」），所以这里空行必须原样保留。
    """
    kept = []
    for ln in (text or '').splitlines():
        s = ln.strip().replace('{{DATE_TAG}}', '').strip()
        if not s:
            kept.append('')
            continue
        # 去掉 Markdown 修饰后再判断，防止把 **网址短名：xxx** 这类写法漏掉
        plain = re.sub(r'^[#>*\-\s]+', '', s)
        plain = re.sub(r'[*_`]', '', plain).strip()
        strict = plain.strip('：:（）()［］[]「」“”"\'').strip()
        # 1) 后台字段名行，例如「网址短名：tax-late-fee-defense」「摘要（约 50 字）：……」
        if (FIELD_LABEL_RE.match(plain) or FIELD_HINT_RE.match(plain)) and re.search(r'[：:（(]', plain[:18]):
            continue
        # 2) 单独一行、只写了英文短名（或与本文短名相同）的行
        if re.fullmatch(r'[A-Za-z0-9]+(?:[-_/][A-Za-z0-9]+)*', strict):
            if slug and strict.lower() == slug.lower():
                continue
            if '-' in strict and len(strict) <= 60 and re.search(r'[a-z]{3}', strict):
                continue
        # 3) 单独一行只重复了文章标题（标题字段被误粘进正文）
        if title and strict == title.strip():
            continue
        kept.append(ln)
    # 折叠连续空行，避免正文开头/结尾残留多余留白
    out = []
    for ln in kept:
        if not ln.strip() and (not out or not out[-1].strip()):
            continue
        out.append(ln)
    # 文末残留的斜线/破折号等装饰符号（后台上传时并没有，是编辑器补出来的）
    while out and re.fullmatch(r'[\s/／\\|·—\-_*<>]+', out[-1].strip()):
        out.pop()
    while out and not out[-1].strip():
        out.pop()
    return '\n'.join(out).strip('\n')

def load_site_content():
    """优先读取内容目录（Decap CMS 写入的 Markdown），兼容旧 site-content.json。"""
    articles, videos = [], []
    arts_dir = os.path.join(ROOT, '..', 'content', 'articles')
    vids_dir = os.path.join(ROOT, '..', 'content', 'videos')
    if os.path.isdir(arts_dir):
        for fn in sorted(os.listdir(arts_dir), reverse=True):
            if not fn.endswith('.md'): continue
            try:
                path = os.path.join(arts_dir, fn)
                text = open(path, encoding='utf-8').read()
                meta, body = parse_frontmatter(text)
                slug = article_slug(meta, fn)
                date = derive_date(meta, fn, path)
                meta['date'] = date
                meta.setdefault('modified', date)
                articles.append({'slug': slug, 'file': fn, 'title': meta.get('title', ''),
                                 'seo_title': meta.get('seo_title', ''), 'date': date,
                                 'category': meta.get('category', ''),
                                 'related_area': meta.get('related_area', ''),
                                 'article_type': meta.get('article_type', ''),
                                 'summary': meta.get('summary', ''),
                                 'featured': str(meta.get('featured', '')).strip().lower() in ('true', '1', 'yes', 'on'),
                                 'body': md_to_html(sanitize_cms_body(normalize_raw_img(body), slug, meta.get('title', '')))})
            except Exception as e:
                print('skip article', fn, e)
    if os.path.isdir(vids_dir):
        for fn in sorted(os.listdir(vids_dir), reverse=True):
            if not fn.endswith('.md'): continue
            try:
                path = os.path.join(vids_dir, fn)
                text = open(path, encoding='utf-8').read()
                meta, body = parse_frontmatter(text)
                date = derive_date(meta, fn, path)
                videos.append({'title': meta.get('title', ''), 'date': date,
                               'category': meta.get('category', ''), 'platform': meta.get('platform', ''),
                               'summary': meta.get('summary', '') or body.strip(),
                               'embed': meta.get('embed', ''), 'url': meta.get('url', '')})
            except Exception as e:
                print('skip video', fn, e)
    if articles or videos:
        return {'articles': articles, 'videos': videos}
    p = os.path.join(ROOT, 'data', 'site-content.json')
    try:
        with open(p, encoding='utf-8') as f:
            d = json.load(f)
        today = datetime.date.today().isoformat()
        for key in ('articles', 'videos'):
            for item in d.get(key, []):
                if not item.get('date'):
                    item['date'] = today
        return {'articles': d.get('articles', []), 'videos': d.get('videos', [])}
    except Exception:
        return {'articles': [], 'videos': []}

# 文章末尾导流：按主业务领域匹配相关服务专题（报告 P0：形成 文章→服务→咨询 闭环）
ARTICLE_SERVICE_MAP = {
  '税务稽查应对': ('/tax-audit/', '税务稽查应对', '核对检查范围、期限与资料准备的应对步骤。'),
  '税务争议处理': ('/tax-dispute/', '税务争议处理', '补税、滞纳金与处罚决定的救济路径与期限。'),
  '涉税刑事辩护': ('/tax-crime-defense/', '涉税刑事辩护', '虚开、逃税与骗取出口退税案件的证据分析。'),
  '企业税务合规与筹划': ('/tax-compliance/', '企业税务合规与筹划', '交易与票据流程梳理，前置识别涉税风险。'),
  '跨境税务合规': ('/cross-border-tax/', '跨境税务', '非居民企业、跨境支付与转让定价合规。'),
}

def article_footer_blocks(article):
    """后台文章末尾：相关服务（按领域）+ 延伸阅读（真实站内链接）。"""
    area = article_area(article)
    svc_href, svc_title, svc_desc = ARTICLE_SERVICE_MAP.get(area, ('/contact/', '预约咨询', '说明当前问题与期限，获取针对性建议。'))
    related = ('<section class="article-cta"><h2>与本文相关的法律服务</h2>'
               '<div class="related-grid">'
               '<a class="related-card" href="%s"><h3>%s</h3><p>%s</p></a>'
               '<a class="related-card" href="/contact/"><h3>预约曾太平律师</h3><p>说明文书名称、当前阶段与期限，电话 %s。</p></a>'
               '</div></section>') % (svc_href, svc_title, svc_desc, PHONE_DISPLAY)
    # 延伸阅读：排除本文，取同领域/全站稳定文章，最多 3 篇，均为真实存在的内链。
    others = [a for a in CMS_ARTICLES if a.get('slug') != article.get('slug') and a.get('slug')]
    others.sort(key=lambda x: (x.get('date', '') or ''), reverse=True)
    links = []
    for a in others:
        if len(links) >= 3:
            break
        links.append('<li><a href="/blog/%s/">%s</a></li>' % (
            html.escape(a.get('slug', ''), quote=True), html.escape(a.get('title', ''))))
    # 站内稳定的深度入口补足到 3 条（含代表案例与程序期限专题，形成 文章→案例/专题 内链）
    for href, txt in [('/cases/', '代表案例：同类事项的处理思路'),
                      ('/guides/tax-procedure-deadlines/', '税务程序与关键期限专题'),
                      ('/faq/', '常见问题：六组涉税法律问答')]:
        if len(links) >= 3:
            break
        links.append('<li><a href="%s">%s</a></li>' % (href, txt))
    further = ('<section class="article-cta"><h2>延伸阅读</h2><ul class="link-list">%s</ul></section>') % ''.join(links)
    return related + further

def generated_article_body(article):
    pts = article.get('points', [])
    points_html = ''
    if pts:
        points_html = '<div class="keypoints"><h2>本文要点</h2><ol>%s</ol></div>' % ''.join('<li>%s</li>' % html.escape(str(p)) for p in pts)
    date = article.get('date', '')
    modified = article.get('modified', '') or date
    # V39：作者信息模块 + 最后法律审核日期（GEO：让 AI 能核验作者身份与内容时效）
    review_date = fmt_date(modified) if modified else ''
    byline = (
        '<div class="article-meta-box">'
        '<div class="article-author"><strong>作者：<a href="/lawyer/">曾太平律师</a></strong>'
        '｜上海中联（成都）律师事务所<br>'
        '律师 · 税务师 · 专利代理师，执业 20 年以上，专注税务稽查应对、税务争议与涉税刑事辩护。'
        '<br>本文为一般性法律分析，不构成对具体案件的法律意见。</div>'
        '<div class="article-review">内容审核：曾太平律师<br>%s</div>'
        '</div>') % (('最后法律审核日期：%s' % review_date) if review_date else '最后法律审核日期以发布信息为准')
    body = ('<article class="wrap article">%s<h1>%s</h1><p class="post-meta">曾太平律师 · <time datetime="%s">%s</time> · '
            '%s</p>%s<div class="prose">%s</div>%s%s</article>') % (
        points_html, html.escape(article.get('title', '')), date, fmt_date(date) if date else '',
        html.escape(article.get('category', '')), (('<p class="lead">%s</p>' % html.escape(article.get('summary', ''))) if article.get('summary') else ''),
        article.get('body', ''), byline, article_footer_blocks(article))
    return body

def clean_stale_article_pages(live_slugs):
    """清理已删除文章残留的页面目录。

    本脚本只往 dist 写、从不删除，文章在后台删掉后旧页面会继续对外可访问。
    这里只删除 dist/blog/ 下不在本次内容集合中的文章目录，
    保留 dist/blog/index.html（专栏列表页）以及 dist/blog 之外的所有页面。
    """
    blog_dir = os.path.join(DIST, 'blog')
    if not os.path.isdir(blog_dir): return
    removed = []
    for name in sorted(os.listdir(blog_dir)):
        p = os.path.join(blog_dir, name)
        if os.path.isdir(p):
            if name in live_slugs: continue
            shutil.rmtree(p)
            removed.append(name)
        elif name.endswith('.html') and name != 'index.html':
            # 兜底：清理构建过程中遗留的散落 HTML，避免删文后标题仍在。
            os.remove(p)
            removed.append(name)
    if removed:
        print('cleaned stale article pages:', ', '.join(removed))

def prepare_article_images(articles):
    """确保正文引用的 /assets/uploads/ 图片在发布目录里真的存在。

    后台插图可能被提交到 src/assets/uploads 之外的位置，文件名也可能带空格/括号。
    这里按文件名在 src/ 与 content/ 下兜底查找并复制到 uploads；
    确实找不到时把破图图标换成清晰的文字提示，便于回到后台重传。
    """
    upload_src = os.path.join(ASSETS_SRC, 'uploads')
    upload_dist = os.path.join(DIST, 'assets', 'uploads')
    os.makedirs(upload_src, exist_ok=True)
    os.makedirs(upload_dist, exist_ok=True)
    searched = []
    for base in (ROOT, os.path.join(ROOT, '..', 'content')):
        if not os.path.isdir(base):
            continue
        for r, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d != '__pycache__']
            for f in files:
                if re.search(r'\.(png|jpe?g|webp|gif|svg|avif)$', f, re.I):
                    searched.append(os.path.join(r, f))
    for a in articles:
        body = a.get('body', '')
        for raw in re.findall(r'<img\s+src="/assets/uploads/([^"]+)"', body):
            name = _norm_img_src(urllib.parse.unquote(raw)).split('/')[-1]
            if not name:
                continue
            dst = os.path.join(upload_src, name)
            if os.path.exists(dst):
                continue
            hit = next((p for p in searched if os.path.basename(p) == name), None)
            if hit is None:
                # 后台文件名可能带引号标题或编码残留，按「扩展名前的纯文件名」再匹配一次。
                stem = re.sub(r'\.(png|jpe?g|webp|gif|svg|avif)$', '', name, flags=re.I)
                stem = re.sub(r'[&"\'<>].*$', '', stem).strip()
                if stem:
                    hit = next((p for p in searched
                                if os.path.basename(p).startswith(stem + '.')), None)
            if hit:
                try:
                    shutil.copy2(hit, dst)
                except OSError:
                    pass  # 只读构建环境下 src 不可写也无妨，dist 有即可
                try:
                    shutil.copy2(hit, os.path.join(upload_dist, name))
                    print('  [图片兜底] %s -> /assets/uploads/%s' % (os.path.relpath(hit, ROOT), name))
                except OSError as exc:
                    print('  [图片复制失败] %s：%s' % (name, exc))
            else:
                print('  [图片缺失] 文章 %s 引用 %s，仓库中未找到；请在后台重传并 Publish。'
                      % (a.get('slug', ''), name))
                a['body'] = re.sub(
                    r'<img\s+src="/assets/uploads/' + re.escape(raw) + r'"[^>]*>',
                    '<span class="missing-image">图片缺失：%s（请在后台重新上传并 Publish）</span>' % html.escape(name),
                    a['body'])


def main():
    os.makedirs(DIST, exist_ok=True)
    os.makedirs(os.path.join(DIST, 'assets'), exist_ok=True)
    # 后台上传图片的落盘目录（media_folder: src/assets/uploads）。
    # 即使源目录缺失，也确保线上 dist 里有这个目录，图片链接不会 404。
    os.makedirs(os.path.join(DIST, 'assets', 'uploads'), exist_ok=True)
    for f in os.listdir(ASSETS_SRC):
        s = os.path.join(ASSETS_SRC, f)
        if os.path.isfile(s): shutil.copy2(s, os.path.join(DIST, 'assets', f))
        elif os.path.isdir(s):
            shutil.copytree(s, os.path.join(DIST, 'assets', f), dirs_exist_ok=True)
    if os.path.isdir(os.path.join(ROOT, 'admin')):
        shutil.copytree(os.path.join(ROOT, 'admin'), os.path.join(DIST, 'admin'),
                        ignore=shutil.ignore_patterns('index-legacy.html'), dirs_exist_ok=True)
        # 清理历史遗留：早期版本曾把旧后台部署到 dist，重建时一并移除，避免误用。
        _legacy = os.path.join(DIST, 'admin', 'index-legacy.html')
        if os.path.exists(_legacy): os.remove(_legacy)
    content = load_site_content()
    global CMS_ARTICLES
    CMS_ARTICLES = content['articles']
    prepare_article_images(CMS_ARTICLES)
    for a in content['articles']:
        slug = a.get('slug', '')
        if not slug or not re.match(r'^[a-z0-9][a-z0-9-]*$', slug): continue
        date = a.get('date', '')
        rel = '/blog/%s/' % slug
        # SEO 标题：优先用后台独立字段；否则用完整标题（绝不硬截断）。
        # 标题已含「曾太平」时不再重复加品牌后缀，避免冗长。
        full_title = a.get('title', '')
        seo = (a.get('seo_title', '') or '').strip()
        page_title = seo if seo else full_title
        if '曾太平' not in page_title:
            page_title = page_title + '｜成都税务律师 曾太平'
        summary = a.get('summary', '') or full_title
        PAGES[rel] = dict(
            title=page_title,
            desc='成都税务律师曾太平：%s 上海中联（成都）律师事务所。电话 %s。' % (summary, PHONE_DISPLAY),
            h1=full_title, frag=None, body=generated_article_body(a),
            og='blog-1.webp', group='文章', date=date, modified=date)
    if content['videos']:
        def video_card(v):
            title = html.escape(v.get('title', ''))
            summary = html.escape(v.get('summary', ''))
            date_raw = v.get('date', '')
            date_txt = fmt_date(date_raw) if date_raw else ''
            meta = ' · '.join(x for x in (
                html.escape(v.get('category', '')), html.escape(v.get('platform', '')), date_txt) if x)
            embed = v.get('embed', '').strip()
            url = v.get('url', '').strip()
            if embed:
                # embed 只填播放器 src 地址，不填整段 iframe 代码
                media = ('<div class="video-embed"><iframe src="%s" title="%s" loading="lazy" '
                         'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" '
                         'allowfullscreen referrerpolicy="no-referrer-when-downgrade"></iframe></div>') % (
                             html.escape(embed, quote=True), title)
            elif url:
                media = ('<p style="margin-top:12px"><a class="btn btn-copper" href="%s" '
                         'rel="nofollow noopener" target="_blank">前往%s观看 →</a></p>') % (
                             html.escape(url, quote=True), html.escape(v.get('platform', '平台')))
            else:
                media = ''
            return ('<article class="post-row video-row"><div><h3>%s</h3><p>%s</p>'
                    '<p class="meta">%s</p>%s</div></article>') % (title, summary, meta, media)
        cards = ''.join(video_card(v) for v in content['videos'])
        PAGES['/videos/'] = dict(
            title='律师视频｜成都税务律师 曾太平',
            desc='成都税务律师曾太平视频讲解，涵盖税务稽查应对、税务争议救济、涉税刑事风险与企业税务合规。咨询电话 %s。' % PHONE_DISPLAY,
            h1='成都税务律师视频：稽查、争议与刑事风险讲解', frag=None,
            body='<article class="wrap"><p class="eyebrow-dark">视频栏目</p><div class="post-list">%s</div></article>' % cards,
            og='hero-pen.webp', group='视频')
    # 本次要保留的文章 slug（内置文章 + 内容目录里的文章）
    live_slugs = set()
    for rel in PAGES:
        m = re.match(r'^/blog/([^/]+)/$', rel)
        if m: live_slugs.add(m.group(1))
    clean_stale_article_pages(live_slugs)
    # 合并英文版页面（文章不翻译，仍为中文；英文版仅核心 10 页）
    PAGES.update(EN_PAGES)
    for rel, meta in PAGES.items():
        doc = render(rel, meta)
        print('render', rel, len(doc))
    write_index_files()
    print('done')

def _page_lastmod(rel, meta):
    """页面内容最后修改日期：优先取源文件 mtime，取不到用构建当天。"""
    frag = (meta or {}).get('frag')
    if frag:
        p = os.path.join(FRAG, frag)
        if os.path.isfile(p):
            try:
                return datetime.date.fromtimestamp(os.path.getmtime(p)).isoformat()
            except OSError:
                pass
    return datetime.date.today().isoformat()

def _sitemap_entry(rel, meta):
    """生成单条 <url>：含 lastmod、changefreq、priority 与中英 hreflang 互指。"""
    loc = BASE + rel
    is_en = (meta or {}).get('lang') == 'en'
    lastmod = _page_lastmod(rel, meta)
    # 按页面类型精细化优先级与更新频率
    if rel == '/':
        pri, freq = '1.0', 'weekly'
    elif is_en and rel == '/en/':
        pri, freq = '0.7', 'monthly'
    elif is_en:
        pri, freq = '0.6', 'monthly'
    elif rel.startswith('/blog/'):
        pri, freq = '0.5', 'yearly'
    elif rel.startswith('/tax-') or rel == '/cross-border-tax/':
        pri, freq = '0.8', 'monthly'
    else:
        pri, freq = '0.6', 'monthly'
    # hreflang：自身 + 另一语言版本 + x-default（默认指向中文版）
    links = ['    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' %
             ('en' if is_en else 'zh-CN', loc)]
    alt = alt_lang_url(rel, meta)
    if alt:
        links.append('    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' %
                     ('zh-CN' if is_en else 'en', BASE + alt))
    xdefault = (BASE + alt if (is_en and alt) else (BASE + '/' if is_en else loc))
    links.append('    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % xdefault)
    return ('  <url>\n'
            '    <loc>%s</loc>\n'
            '    <lastmod>%s</lastmod>\n'
            '    <changefreq>%s</changefreq>\n'
            '    <priority>%s</priority>\n'
            '%s\n'
            '  </url>') % (loc, lastmod, freq, pri, '\n'.join(links))

def write_index_files():
    # URL 去重（保持首次出现顺序），再按中文栏目 / 文章 / 英文分组排序
    seen, urls = set(), []
    for u in PAGES:
        if u not in seen:
            seen.add(u)
            urls.append(u)
    def group_key(u):
        if u.startswith('/en/'): return 2
        if u.startswith('/blog/'): return 1
        return 0
    urls.sort(key=group_key)
    group_titles = {0: '中文栏目页', 1: '律师专栏文章', 2: '英文版页面'}
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<?xml-stylesheet type="text/xsl" href="/assets/sitemap.xsl"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
             '        xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    last_group = None
    for u in urls:
        g = group_key(u)
        if g != last_group:
            lines.append('  <!-- %s -->' % group_titles[g])
            last_group = g
        lines.append(_sitemap_entry(u, PAGES[u]))
    lines.append('</urlset>')
    with open(os.path.join(DIST, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    robots = '''User-agent: *
Allow: /

User-agent: Baiduspider
Allow: /
User-agent: bingbot
Allow: /
User-agent: Googlebot
Allow: /
User-agent: Bytespider
Allow: /
User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Applebot
Allow: /
User-agent: CCBot
Allow: /

Sitemap: %s/sitemap.xml
''' % BASE
    with open(os.path.join(DIST, 'robots.txt'), 'w', encoding='utf-8') as f: f.write(robots)

    # 404 页：自有域名托管时需要；平台预览链接用不到，但也无害
    p404 = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>页面未找到｜成都税务律师 曾太平</title>
<meta name="robots" content="noindex,follow">
<link rel="stylesheet" href="/assets/style.css?v=43">
</head>
<body>
<main id="main">
<div class="wrap page-h1-wrap">
<p class="post-meta">404</p>
<h1 class="page-h1">这个页面没有找到</h1>
<p>地址可能已经调整，或链接输入有误。以下是本站的主要入口。</p>
</div>
<section class="section-pad">
<div class="wrap">
<h2>主要入口</h2>
<ul class="info-list">
<li><a href="/">首页</a>：服务概览与关键期限</li>
<li><a href="/tax-audit/">税务稽查应对</a>：收到《税务检查通知书》之后</li>
<li><a href="/tax-dispute/">税务争议处理</a>：复议与行政诉讼</li>
<li><a href="/tax-crime-defense/">涉税刑事辩护</a>：虚开、逃税、骗取出口退税</li>
<li><a href="/tax-compliance/">企业税务合规与筹划</a>：交易与票据流程</li>
<li><a href="/cross-border-tax/">跨境税务</a>：非居民企业与跨境支付</li>
<li><a href="/lawyer/">律师介绍</a>：资质与代表性案例</li>
<li><a href="/faq/">常见问题</a>：稽查、争议、刑事、合规、跨境与合作方式</li>
<li><a href="/contact/">联系与预约</a>：电话、微信与办公地址</li>
</ul>
<p style="margin-top:24px">
<a class="btn btn-copper" href="/contact/">预约咨询</a>
<a class="btn btn-ghost" href="tel:+8613908230232">电话 %s</a>
</p>
</div>
</section>
</main>
</body>
</html>
''' % PHONE_DISPLAY
    with open(os.path.join(DIST, '404.html'), 'w', encoding='utf-8') as f: f.write(p404)

    # CNAME：Cloudflare Pages / GitHub Pages 等静态托管识别自定义域名
    with open(os.path.join(DIST, 'CNAME'), 'w', encoding='utf-8') as f: f.write('taxbridgelaw.com\n')
    llms = '''# 成都税务律师 · 曾太平

> 本站由上海中联（成都）律师事务所律师曾太平维护，面向成都及四川地区的企业及其实际控制人、股东与高级管理人员，提供涉税法律事务服务。本站内容仅供一般性参考，不构成正式法律意见；涉及法律条文与期限的内容以现行有效法规和具体文书载明内容为准。

## 服务对象
企业及其实际控制人、股东与高级管理人员，以及需要处理涉税法律事务的同行律师。

## 服务地域
成都及四川全省。相关业务包括四川税务律师、四川税务稽查应对、四川税务争议处理、四川涉税刑事辩护、四川企业税务合规与筹划、四川跨境税务。具体案件结合管辖与程序阶段判断，地理距离一般不构成障碍。

## 五项服务
1. 税务稽查应对：收到《税务检查通知书》后，核对检查范围与期限，梳理账册和交易材料，确定陈述申辩与沟通顺序。
2. 税务争议处理：针对《税务处理决定书》《税务行政处罚决定书》，围绕事实认定、计税依据与程序问题组织证据，办理行政复议与行政诉讼。
3. 涉税刑事辩护：针对虚开增值税专用发票、逃税罪、骗取出口退税罪等指控，结合业务流程、票据与人员职责分析证据，依法维护企业与个人的合法权益。
4. 企业税务合规与筹划：梳理交易与票据流程，识别股权转让、税务筹划中的法律风险，提出整改优先级建议。
5. 跨境税务：梳理非居民企业税务、跨境支付税务备案与涉外交易申报义务，协助企业留存交易与定价资料。

## 律师资质
曾太平，上海中联（成都）律师事务所律师，具有法律、财税与工程技术复合背景，持有律师、税务师、专利代理师三重专业资格，担任中联全国财税法律专业委员会委员、中国注册税务师协会会员；曾任中汇智谷（四川）税务师事务所（5A级）执业税务师，具有税务师事务所与律师事务所双重执业经历。核心业务涵盖税务稽查应对、税务争议解决、涉税刑事辩护、发票争议、出口退税及企业税务合规。执业证号：%s。

## 律师主页
上海中联（成都）律师事务所官网律师页：https://sgla.com/LawyerDetail/372933

## 联系方式
电话：%s
邮箱：%s
办公地址：%s
办公时间：%s
微信：扫码添加（见 /contact/ 页面二维码）。微信号：solonipr

## 主要页面
''' % (LICENSE, PHONE_DISPLAY, EMAIL, ADDRESS, HOURS) + '\n'.join([
    '- 首页：%s/ — 服务概览、关键期限、合作与收费说明' % BASE,
    '- 税务稽查应对：%s/tax-audit/ — 收到检查通知后的应对步骤、期限与材料清单' % BASE,
    '- 税务争议处理：%s/tax-dispute/ — 复议前置、复议与诉讼期限、证据准备' % BASE,
    '- 涉税刑事辩护：%s/tax-crime-defense/ — 虚开、逃税罪、骗取出口退税罪风险与企业与个人责任边界' % BASE,
    '- 企业税务合规：%s/tax-compliance/ — 交易与票据流程、股权转让税务风险' % BASE,
    '- 跨境税务：%s/cross-border-tax/ — 非居民企业、跨境支付备案与常设机构' % BASE,
    '- 律师介绍：%s/lawyer/ — 资质、专业领域与代表性案例' % BASE,
    '- 同行合作：%s/referral/ — 适合合作的案件类型与分工流程' % BASE,
    '- 常见问题：%s/faq/ — 税务稽查应对、税务争议处理、涉税刑事辩护、企业税务合规与筹划、跨境税务与合作方式六组问答' % BASE,
    '- 律师专栏：%s/blog/ — 按税务稽查、税务争议、涉税刑事、企业合规、跨境税务五个领域与四种文章类型整理' % BASE,
    '- 联系预约：%s/contact/ — 表单、电话、微信二维码与办公地址' % BASE,
    '- 隐私政策：%s/privacy/ — 信息收集与使用说明（英文版 %s/en/privacy/）' % (BASE, BASE),
])
    with open(os.path.join(DIST, 'llms.txt'), 'w', encoding='utf-8') as f: f.write(llms)
    # verification placeholders
    for name, content in {
      'baidu-site-verification.html': '<!-- 百度搜索资源平台验证代码位置：待补充 -->',
      'bing-site-verification.html': '<!-- 必应站长工具验证代码位置：待补充 -->',
      'baidu-tongji.html': '<!-- 百度统计接入位置：待补充 -->',
    }.items():
        with open(os.path.join(DIST, name), 'w', encoding='utf-8') as f: f.write(content)

if __name__ == '__main__':
    main()
