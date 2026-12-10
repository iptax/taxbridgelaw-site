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

# ---------------------------------------------------------------- 页面元数据
PAGES = {
  '/': dict(
    title='成都税务律师曾太平｜税务稽查、税务争议与涉税刑事辩护',
    desc='成都税务律师曾太平，具有律师、税务师及专利代理师资格，专注税务稽查应对、税务行政复议与诉讼、涉税刑事辩护、企业税务合规及跨境税务法律服务，为企业及其实际控制人、股东与高级管理人员提供专业税务法律服务。',
    h1='成都税务律师：专注税务争议解决与涉税刑事法律服务',
    frag='home.html', og='hero-pen.webp', group='首页'),
  '/tax-audit/': dict(
    title='税务稽查应对｜成都税务律师 曾太平',
    desc='成都税务稽查律师曾太平，为企业及其实际控制人、股东与高级管理人员处理《税务检查通知书》应对、账册核对、陈述申辩与稽查沟通。执业20年以上。电话 139 0823 0232。',
    h1='成都税务稽查律师：收到税务检查通知后，企业如何有序应对',
    frag='tax-audit.html', og='blog-1.webp', group='稽查'),
  '/tax-dispute/': dict(
    title='税务争议处理｜成都税务律师 曾太平',
    desc='成都税务行政复议律师曾太平，处理税务处理决定、处罚决定的复议与行政诉讼，围绕事实认定、计税依据和程序组织证据。服务成都及四川企业，电话 139 0823 0232。',
    h1='成都税务争议律师：对税务处理或处罚决定不服，如何依法救济',
    frag='tax-dispute.html', og='blog-3.webp', group='争议'),
  '/tax-crime-defense/': dict(
    title='涉税刑事辩护｜成都税务律师 曾太平',
    desc='成都涉税刑事辩护律师曾太平，处理虚开增值税专用发票、逃税罪、骗取出口退税罪等案件，财务负责人被经侦传唤时同步维护企业与个人权益。电话 139 0823 0232。',
    h1='成都涉税刑事辩护律师：企业与个人责任交织时，如何依法维护合法权益',
    frag='tax-crime-defense.html', og='blog-2.webp', group='刑事'),
  '/tax-compliance/': dict(
    title='企业税务合规与筹划｜成都税务律师 曾太平',
    desc='成都企业税务合规律师曾太平，为成都及四川企业提供交易与票据流程梳理、股权转让税务、税务筹划法律风险评估。律师税务师双资格，电话 139 0823 0232。',
    h1='成都企业税务合规律师：在稽查之前识别交易与票据中的涉税风险',
    frag='tax-compliance.html', og='card-04.webp', group='合规'),
  '/cross-border-tax/': dict(
    title='跨境税务合规｜成都税务律师 曾太平',
    desc='成都跨境税务律师曾太平，协助企业梳理非居民企业税务、跨境支付税务备案与涉外交易申报义务，服务成都及四川企业。律师税务师双资格，电话 139 0823 0232。',
    h1='成都跨境税务律师：梳理涉外交易与跨境资金往来的申报义务',
    frag='cross-border-tax.html', og='card-05.webp', group='合规'),
  '/lawyer/': dict(
    title='曾太平律师介绍｜成都税务律师 曾太平',
    desc='曾太平律师，上海中联（成都）律师事务所律师，兼具税务师资格，执业20年以上，专注税务稽查应对、税务争议与涉税刑事辩护。咨询电话 139 0823 0232。',
    h1='曾太平律师：律师与税务师双资格，专注涉税法律事务20年以上',
    frag='lawyer.html', og='hero-pen.webp', group='律师'),
  '/referral/': dict(
    title='同行合作｜成都税务律师 曾太平',
    desc='成都税务律师曾太平接受同行合作涉税案件，明确案件类型、分工方式、资料交接流程并尊重原代理关系。上海中联（成都）律师事务所，电话 139 0823 0232。',
    h1='同行合作：涉税稽查、争议与刑事案件的协同办案方式',
    frag='referral.html', og='hero-pen.webp', group='合作'),
  '/faq/': dict(
    title='涉税法律常见问题｜成都税务律师 曾太平',
    desc='成都税务律师曾太平解答税务稽查追征期、复议前置、复议与诉讼期限、逃税罪不予追究条件、虚开发票罪认定、处罚时效等常见问题。电话 139 0823 0232。',
    h1='涉税法律常见问题：稽查、争议、刑事与合作方式',
    frag='faq.html', og='hero-pen.webp', group='问答'),
  '/blog/': dict(
    title='律师专栏｜成都税务律师 曾太平',
    desc='成都税务律师曾太平专栏，按稽查应对、争议救济、刑事风险、合规实务、实务观察分类，梳理企业及其实际控制人、股东与高级管理人员常遇到的涉税法律问题。电话 139 0823 0232。',
    h1='成都税务律师专栏：稽查应对、争议救济、刑事风险与合规实务',
    frag='blog.html', og='blog-1.webp', group='专栏'),
  '/blog/tax-audit-notice-first-step/': dict(
    title='收到税务稽查通知书怎么办｜成都税务律师 曾太平',
    desc='成都税务律师曾太平解析收到税务检查通知书后的内部预案、统一沟通窗口与资料核对顺序，说明相关期限与法律依据。电话 139 0823 0232。',
    h1='收到税务稽查通知书，企业该如何迈出第一步？',
    frag='post-audit-notice.html', og='blog-1.webp', group='文章',
    date='2026-11-19', modified='2026-11-19'),
  '/blog/virtual-invoice-criminal-risk/': dict(
    title='虚开发票刑事风险识别｜成都税务律师 曾太平',
    desc='成都涉税刑事辩护律师曾太平解析虚开增值税专用发票的认定边界、法释〔2024〕4号要点与企业票据流程风险识别。电话 139 0823 0232。',
    h1='虚开增值税发票的刑事风险，企业如何识别与预防？',
    frag='post-virtual-invoice.html', og='blog-2.webp', group='文章',
    date='2026-11-10', modified='2026-11-10'),
  '/blog/reconsideration-or-litigation/': dict(
    title='税务复议还是诉讼｜成都税务律师 曾太平',
    desc='成都税务争议律师曾太平说明纳税争议复议前置、罚款可直接起诉、复议60日与起诉15日等期限，帮助选择救济路径。电话 139 0823 0232。',
    h1='发生税务争议后，该选行政复议还是行政诉讼？',
    frag='post-remedy.html', og='blog-3.webp', group='文章',
    date='2026-10-27', modified='2026-10-27'),
  '/contact/': dict(
    title='联系与预约咨询｜成都税务律师 曾太平',
    desc='联系成都税务律师曾太平：电话 139 0823 0232，办公地址成都市金牛区蜀西路42号。服务成都及四川企业及其实际控制人、股东与高级管理人员处理涉税法律事务。',
    h1='联系与预约：先说眼前最紧要的事',
    frag='contact.html', og='hero-pen.webp', group='联系'),
  '/privacy/': dict(
    title='隐私政策｜成都税务律师 曾太平',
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
    h1='Chengdu Tax Lawyer: Focused on Tax Dispute Resolution and Tax-Related Criminal Legal Services',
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
    desc='Attorney Zeng Taiping, lawyer at SGLA LAW FIRM, Chengdu, member of the SGLA Fiscal & Tax Law Committee and the China Certified Tax Agents Association, also a tax accountant and patent agent, with over 20 years focused on tax law. Call +86 139 0823 0232.',
    h1='Attorney Zeng Taiping: lawyer and tax accountant, focused on tax law for over 20 years',
    frag='en/lawyer.html', og='hero-pen.webp', group='律师', lang='en'),
  '/en/referral/': dict(
    title='Co-Counsel Cooperation | Chengdu Tax Lawyer Zeng Taiping',
    desc='Chengdu tax lawyer Zeng Taiping accepts tax-related co-counsel matters from fellow lawyers, with clear case types, division of work, document handover and respect for the original representation. SGLA LAW FIRM. Call +86 139 0823 0232.',
    h1='Co-counsel cooperation: how tax audit, dispute and criminal cases are handled together',
    frag='en/referral.html', og='hero-pen.webp', group='合作', lang='en'),
  '/en/faq/': dict(
    title='Tax Law FAQ | Chengdu Tax Lawyer Zeng Taiping',
    desc='Chengdu tax lawyer Zeng Taiping answers common questions on audit recovery periods, the reconsideration prerequisite, reconsideration and litigation deadlines, tax evasion exemptions and falsified invoice offences. Call +86 139 0823 0232.',
    h1='Tax law frequently asked questions: audits, disputes, criminal exposure and cooperation',
    frag='en/faq.html', og='hero-pen.webp', group='问答', lang='en'),
  '/en/contact/': dict(
    title='Contact & Book a Consultation | Chengdu Tax Lawyer Zeng Taiping',
    desc='Contact Chengdu tax lawyer Zeng Taiping: +86 139 0823 0232, office in Jinniu District, Chengdu. Serving businesses and their actual controllers, shareholders and senior executives in Chengdu and Sichuan on tax law matters.',
    h1='Contact and appointment: start with what matters most right now',
    frag='en/contact.html', og='hero-pen.webp', group='联系', lang='en'),
}

# ---------------------------------------------------------------- FAQ 数据
SERVICE_FAQS = {
 '/tax-audit/': [
  ('收到《税务检查通知书》后，企业第一件事做什么？', '先核对文书载明的检查对象、所属期间、检查事项与要求提供资料的期限，并指定一个对外沟通窗口。在此之前不要仓促形成统一口径。可带上通知书、申报资料与核心合同先做初步沟通，具体时间要求以文书载明为准。'),
  ('税务稽查一般会查几年？', '按《税收征收管理法》第五十二条，因税务机关责任少缴税款的，三年内可要求补缴且不加收滞纳金；因纳税人计算错误等失误少缴的，一般追征期三年，特殊情况延长至五年；对偷税、抗税、骗税不受上述期限限制。适用时先确认少缴税款的形成原因。'),
  ('稽查期间企业可以自查补税吗？', '可以，但时点、范围与表述会影响后续定性与滞纳金计算。一般先核对所属期间与账面差异，再决定是否、如何提交自查说明；涉及可能被认定为偷税的情形，更应先固定交易事实后再行推进。'),
  ('股东或财务高管个人被调查，企业能一起处理吗？', '可以。个人所涉事项常与企业交易、内部审批或财务执行相关。我们会把企业资料与个人程序位置放在一起看，分别识别各自需要说明、保存和应对的问题，避免企业陈述与个人陈述相互矛盾。'),
  ('税务稽查应对大约需要准备哪些材料？', '通常需要通知书、检查所属期间的纳税申报表、账簿凭证、合同、发票、银行付款记录、内部审批文件及相关沟通记录。材料不齐也可以先说明所处阶段和期限，再按清单补充。'),
 ],
 '/tax-dispute/': [
  ('对税务处理决定不服，可以直接起诉吗？', '不可以。纳税争议须先依照决定缴纳税款及滞纳金或者提供相应担保，经税务机关确认后申请行政复议；对复议决定不服才能提起行政诉讼。这一前置程序依据《税收征收管理法》第八十八条。'),
  ('对税务罚款不服怎么办？', '对税务行政处罚决定不服，可以依法申请行政复议，也可以直接向人民法院提起行政诉讼，与纳税争议不同，处罚争议不需要复议前置。期限以文书告知为准，相关依据见《税收征收管理法》第八十八条。'),
  ('税务行政复议和行政诉讼的期限是多久？', '一般情况下，申请行政复议应自知道该行政行为之日起六十日内提出；不服复议决定的，自收到复议决定书之日起十五日内起诉；直接起诉的，通常自知道或应当知道作出行政行为之日起六个月内提出。起算时点结合文书送达情况确定。'),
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
 ('稽查', '税务稽查一般会查几年？', '按《税收征收管理法》第五十二条，因税务机关责任少缴税款的三年内可要求补缴且不加收滞纳金；因纳税人计算错误等失误少缴的，一般追征期三年，特殊情况延长至五年；对偷税、抗税、骗税不受上述期限限制，应先确认少缴税款的形成原因。'),
 ('稽查', '收到《税务检查通知书》后先做什么？', '先核对通知的检查对象、所属期间、事项与提供资料期限，保存原始资料，指定统一的对外沟通窗口。不要在核对账务和交易事实前仓促形成统一解释；可先带上通知与核心合同沟通。'),
 ('稽查', '税务稽查期间可以自查补税吗？', '可以，但时点、范围和书面表述会影响后续定性与滞纳金计算。建议先核对所属期间与账面差异，再决定是否提交自查说明。涉及定性风险的情形，更应先固定交易事实。'),
 ('稽查', '只有股东或财务高管被调查，也能一起处理企业的事吗？', '可以。个人事项往往与企业交易、审批或财务流程相关。我们会同时梳理企业与个人的事实和程序位置，分别识别需要说明、保存和应对的问题，避免陈述相互矛盾。'),
 ('争议', '对补税决定不服，可以直接起诉吗？', '不可以。纳税争议须先缴纳税款及滞纳金或提供相应担保，经税务机关确认后申请行政复议；对复议决定不服才能起诉。前置程序依据《税收征收管理法》第八十八条。'),
 ('争议', '对税务罚款不服怎么办？', '对税务行政处罚决定不服，可以申请行政复议，也可以直接向人民法院提起行政诉讼，不需要以复议为前置程序。期限以文书告知为准，依据《税收征收管理法》第八十八条。'),
 ('争议', '税务行政复议和行政诉讼的期限是多久？', '一般情况下，复议申请应自知道行政行为之日起六十日内提出；不服复议决定的，自收到复议决定书之日起十五日内起诉；直接起诉通常自知道或应当知道行政行为之日起六个月内，起算以文书送达情况为准。'),
 ('争议', '纳税争议中“先缴税或提供担保”如何操作？', '按《税收征收管理法》第八十八条及相关实施细则，纳税担保需经税务机关确认，担保形式、金额和确认程序以主管税务机关要求为准。涉及分期或延缓缴纳的，需以批准文件为依据。'),
 ('争议', '税务文书中告知的期限和法律规定不一致怎么办？', '先以文书载明的期限作为行动基准，同时立即核对现行有效的法律依据；确有疑问的，应尽早通过书面方式向作出机关确认，避免错过救济期间。'),
 ('刑事', '补缴税款后还会被追究刑事责任吗？', '《刑法》第二百零一条第四款规定，经税务机关下达追缴通知后补缴税款、缴纳滞纳金并已受行政处罚的，不予追究刑事责任；但五年内曾因逃避缴纳税款受过刑事处罚或两次以上行政处罚的除外。法释〔2024〕4号进一步明确立案前补缴期限，需结合案件所处阶段适用。'),
 ('刑事', '什么情况会构成虚开增值税专用发票罪？', '依据《刑法》第二百零五条及法释〔2024〕4号第十条，无实际业务开票、超实际抵扣业务开票、虚构交易主体开票、篡改发票电子信息等可能构成本罪；为虚增业绩、融资、贷款等不以骗抵税款为目的且未造成税款损失的，不以本罪论处，认定重点是业务真实性与骗抵税款目的。'),
 ('刑事', '什么情况会构成骗取出口退税罪？', '依据《刑法》第二百零四条及法释〔2024〕4号第七条，假报出口或其他欺骗手段包括使用非法取得的发票申报出口退税、将未负税业务申报为已税业务、冒用他人出口业务、虚构出口业务要素、以伪造单据虚构出口事实等。骗取国家出口退税款十万元以上为“数额较大”，五十万元以上、五百万元以上分别为“数额巨大”“数额特别巨大”（该解释第八条），金额以查实的退税款为准。'),
 ('刑事', '税务违法行为多久之后不再处罚？', '按《税收征收管理法》第八十六条，违反税收法律、行政法规应受行政处罚的行为，五年内未被发现的，不再给予行政处罚。该期限与税款追征期限是不同制度，需分别判断。'),
 ('刑事', '财务负责人或股东个人会承担什么责任？', '通常结合其是否参与决策、是否直接实施相关行为、岗位权限与获益情况判断；单位是否构成犯罪需单独评价。尽早固定岗位职责、审批流程和授权文件有助于厘清边界。'),
 ('刑事', '财务负责人被经侦传唤时，企业应立即做什么？', '先确认传唤文书性质与涉嫌罪名，固定岗位职责与审批资料，避免企业与个人口径冲突；同时梳理相关业务事实与票据流转。是否委托律师及如何配合，建议尽快单独沟通。'),
 ('合作方式', '律师费怎么计算？', '根据案件类型、争议金额、工作内容、复杂程度及所处程序阶段综合确定。税务合规、专项法律顾问及法律咨询等服务，可按服务范围和工作量协商确定固定费用；争议解决、诉讼及刑事辩护等服务，按照适用的律师服务收费规定及委托合同约定执行。本页不作结果承诺。'),
 ('合作方式', '沟通内容会保密吗？', '会。律师对执业活动中知悉的委托人有关情况和信息依法负有保密义务。沟通内容依法保密，请勿在留言中提交完整账册或敏感个人信息，具体保密范围以委托合同与法律规定为准。'),
 ('合作方式', '成都以外的四川其他地市或外省案件能办理吗？', '可以沟通。成都及四川各地市案件通常可以现场办理；外省案件是否适合以及如何安排，取决于文书管辖、办案阶段与资料调取方式。请先说明所在地与当前阶段。'),
 ('合作方式', '同行合作的案件如何衔接？', '先确认现有代理范围、案件阶段与资料交接方式，再围绕涉税问题明确分工。我们会尊重原代理关系，只就约定的涉税事项开展工作，不替代原代理律师的整体服务。'),
]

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
 ('audit', 'How many years does a tax audit usually cover?', 'Under Article 52 of the Law on the Administration of Tax Collection, the general recovery period is three years, extended to five in special cases; tax evasion, refusal to pay tax and tax fraud are not time-limited. The reason the tax was underpaid must be established first.'),
 ('audit', 'What should I do first after receiving a Tax Inspection Notice?', 'Check the scope, period and deadline for documents stated in the notice, preserve the original records, and designate a single communication channel. Do not rush into a unified explanation before the books and transaction facts have been checked; you can start with the notice and key contracts.'),
 ('audit', 'Can I make a voluntary self-correction payment during an audit?', 'Yes, but the timing, scope and written wording affect how the matter is characterized and how the late payment surcharge is calculated. Check the period and book differences first, then decide whether to submit a self-check statement; where characterization risk exists, fix the transaction facts first.'),
 ('audit', 'Can the company\'s matters be handled together if only a shareholder or finance leader is investigated?', 'Yes. Individual matters are often linked to company transactions, approvals or financial processes. We map the facts and procedural positions of both the company and the individual, identify what each needs to explain, preserve and respond to, and avoid contradictory statements.'),
 ('dispute', 'Can I sue directly if I disagree with an additional tax assessment?', 'No. In a tax payment dispute you must first pay the tax and late payment surcharge or provide accepted security, obtain confirmation and apply for administrative reconsideration; only if you disagree with the reconsideration decision may you sue. The prerequisite is based on Article 88 of the Law on the Administration of Tax Collection.'),
 ('dispute', 'What can I do if I disagree with a tax penalty?', 'For an administrative penalty you may apply for administrative reconsideration or sue directly in court, with no reconsideration prerequisite. The deadline is as stated in the document, under Article 88 of the Law on the Administration of Tax Collection.'),
 ('dispute', 'What are the deadlines for reconsideration and administrative litigation?', 'Generally, reconsideration must be applied for within 60 days from the date you became aware of the act; a lawsuit after disagreeing with a reconsideration decision within 15 days of receiving it; a direct lawsuit generally within six months from the date you knew or should have known of the act, with the starting point depending on service of the document.'),
 ('dispute', 'How does "pay first or provide security" work in a tax payment dispute?', 'Under Article 88 of the Law on the Administration of Tax Collection and its implementing rules, tax security must be confirmed by the tax authority; form, amount and procedure follow the competent authority\'s requirements. Instalment or deferred payment requires an approval document.'),
 ('dispute', 'What if the deadline in the tax document conflicts with the law?', 'Use the deadline stated in the document as the operating baseline while immediately checking the law in force; if in doubt, confirm in writing with the issuing authority as early as possible so as not to miss the relief period.'),
 ('crime', 'Can criminal liability still arise after paying the tax?', 'Article 201(4) of the Criminal Law provides that after a recovery notice, paying the tax and surcharge and fully complying with the administrative penalty means no criminal liability is pursued; except where the person received a criminal penalty or two or more administrative penalties for tax evasion within five years. Judicial Interpretation No. 4 (2024) clarifies the pre-filing payment period, applied by case stage.'),
 ('crime', 'What constitutes the offence of falsifying special VAT invoices?', 'Under Article 205 of the Criminal Law and Article 10 of Judicial Interpretation No. 4 (2024), invoicing without a real transaction, above the actual creditable amount, through a fabricated counterparty, or altering invoice electronic data may constitute the offence; invoicing to inflate performance, obtain financing or loans without intent to fraudulently claim tax credits and without tax loss is not punished. The focus is on transaction reality and intent to claim tax credits fraudulently.'),
 ('crime', 'What constitutes the offence of fraudulent export tax refunds?', 'Under Article 204 of the Criminal Law and Article 7 of Judicial Interpretation No. 4 (2024), false declarations or other fraudulent means include using illegally obtained invoices to claim refunds, declaring untaxed business as taxed, using another\'s export business, fabricating export details or using forged documents. A refund of RMB 100,000 or more is "relatively large"; RMB 500,000 and RMB 5,000,000 are "large" and "especially large" (Article 8), based on the verified amount.'),
 ('crime', 'After how long can a tax violation no longer be penalized?', 'Under Article 86 of the Law on the Administration of Tax Collection, a violation not discovered within five years is no longer subject to administrative penalty. This period and the tax recovery period are different regimes and should be assessed separately.'),
 ('crime', 'What personal responsibility may a finance leader or shareholder bear?', 'Generally assessed by whether they took part in decisions, directly carried out the conduct, their role and authority, and any benefit; whether the company constitutes a crime is assessed separately. Preserving job descriptions, approval records and authorization documents early helps clarify the boundary.'),
 ('crime', 'What should a company do immediately when a finance leader is summoned by police?', 'First confirm the nature of the summons document and the alleged offence, preserve job descriptions and approval materials, avoid conflicting positions between company and individual, and map the relevant business facts and invoice flows. Whether to engage a lawyer and how to cooperate should be discussed promptly and separately.'),
 ('coop', 'How are legal fees calculated?', 'Fees are determined by the type of case, amount in dispute, scope of work, complexity and procedural stage. Compliance, advisory and consultation services may be billed as an agreed fixed fee based on scope and workload; dispute resolution, litigation and criminal defense follow the applicable lawyer fee rules and the engagement agreement. This page makes no promise of outcome.'),
 ('coop', 'Will my communications be kept confidential?', 'Yes. Lawyers are legally bound to keep confidential information about clients learned in the course of practice. Communications are protected by law; please do not send complete ledgers or sensitive personal information in a message. The scope of confidentiality is governed by the engagement agreement and the law.'),
 ('coop', 'Can you handle matters outside Chengdu, in other parts of Sichuan or other provinces?', 'We can discuss it. Matters in Chengdu and elsewhere in Sichuan can usually be handled in person; whether an out-of-province matter is suitable and how it would be arranged depends on jurisdiction, the case stage and how documents are obtained. Please state your location and current stage.'),
 ('coop', 'How are co-counsel matters handed over?', 'We first confirm the existing scope of representation, case stage and document handover method, then define the division of work around the tax issues. We respect the original representation, work only on the agreed tax matters and do not replace the original lawyer\'s overall service.'),
]

REVIEW_NOTE = ''

# ---------------------------------------------------------------- 结构化数据
# 后台（content/articles）新写的文章，供 /blog/ 列表页渲染
CMS_ARTICLES = []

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
        'knowsAbout': ['Tax audit response','Tax dispute resolution','Tax-related criminal defense','Corporate tax compliance','Cross-border tax compliance'],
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
      'worksFor': {'@id': BASE + '/#organization'},
      'hasCredential': [
        {'@type': 'EducationalOccupationalCredential', 'credentialCategory': 'professional certification', 'name': '中华人民共和国律师执业证', 'identifier': LICENSE},
        {'@type': 'EducationalOccupationalCredential', 'credentialCategory': 'professional certification', 'name': '税务师资格'},
        {'@type': 'EducationalOccupationalCredential', 'credentialCategory': 'professional certification', 'name': '专利代理师资格'},
      ],
      'knowsAbout': ['税务稽查应对','税务争议处理','涉税刑事辩护','骗取出口退税罪辩护','企业税务合规与筹划','跨境税务合规'],
      'memberOf': [
        {'@type': 'Organization', 'name': '中联全国财税法律专业委员会'},
        {'@type': 'Organization', 'name': '中国注册税务师协会'},
      ],
      'url': BASE + '/lawyer/',
      'sameAs': ['https://sgla.com/LawyerDetail/372933'],
    })
    graphs.append({
      '@type': 'LegalService',
      '@id': BASE + '/#legalservice',
      'name': '成都税务律师 · 曾太平',
      'description': '为成都及四川企业及其实际控制人、股东与高级管理人员处理税务稽查应对、税务争议、涉税刑事辩护、企业税务合规与跨境税务合规。',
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
      'knowsAbout': ['税务稽查应对','税务争议处理','涉税刑事辩护','骗取出口退税罪辩护','企业税务合规与筹划','跨境税务合规'],
      'provider': {'@id': BASE + '/#organization'},
      'employee': {'@id': BASE + '/#person'},
    })
    graphs.append({
      '@type': 'WebSite', '@id': BASE + '/#website',
      'name': '成都税务律师 · 曾太平', 'url': BASE + '/',
      'inLanguage': 'zh-CN',
      'publisher': {'@id': BASE + '/#organization'},
    })
    graphs.append({
      '@type': 'WebPage', '@id': BASE + rel + '#webpage',
      'url': BASE + rel, 'name': meta['h1'],
      'isPartOf': {'@id': BASE + '/#website'},
      'inLanguage': 'zh-CN',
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
          'author': {'@type': 'Person', 'name': NAME, 'url': BASE + '/lawyer/'},
          'publisher': {'@type': 'Organization', 'name': FIRM},
          'datePublished': meta['date'], 'dateModified': meta['modified'],
          'mainEntityOfPage': BASE + rel,
          'image': BASE + '/assets/' + meta['og'],
        })
    if rel != '/':
        parts = [p for p in rel.strip('/').split('/') if p]
        crumbs = [{'@type': 'ListItem', 'position': 1, 'name': '首页', 'item': BASE + '/'}]
        labels = {'tax-audit':'税务稽查应对','tax-dispute':'税务争议处理','tax-crime-defense':'涉税刑事辩护',
                  'tax-compliance':'企业税务合规与筹划','cross-border-tax':'跨境税务合规','lawyer':'曾太平律师',
                  'referral':'同行合作','faq':'常见问题','blog':'律师专栏','contact':'联系与预约',
                  'privacy':'隐私政策','tax-audit-notice-first-step':'收到税务稽查通知书怎么办',
                  'virtual-invoice-criminal-risk':'虚开发票刑事风险识别','reconsideration-or-litigation':'税务复议还是诉讼','videos':'律师视频'}
        # 后台发布的文章没有固定中文标签，末级面包屑改用文章标题，避免把网址短名暴露在标题上方。
        if rel.startswith('/blog/') and parts:
            if parts[-1] not in labels and meta.get('h1'):
                labels[parts[-1]] = meta['h1']
        for i, p in enumerate(parts, start=2):
            crumbs.append({'@type':'ListItem','position':i,'name':labels.get(p,p),
                           'item': BASE + '/' + '/'.join(parts[:i-1]) + '/'})
        graphs.append({'@type':'BreadcrumbList','@id':BASE + rel + '#breadcrumb','itemListElement':crumbs})
    return {'@context':'https://schema.org','@graph':graphs}

def faq_html(items):
    out = ['<div class="faq-list">']
    for q, a in items:
        out.append('<details class="faq-item"><summary><span class="faq-q">%s</span><span class="faq-icon" aria-hidden="true">＋</span></summary><div class="faq-a"><p>%s</p></div></details>' % (html.escape(q), a))
    out.append('</div>')
    return '\n'.join(out)

def breadcrumb(rel, meta=None):
    if rel == '/': return ''
    parts = [p for p in rel.strip('/').split('/') if p]
    labels = {'tax-audit':'税务稽查应对','tax-dispute':'税务争议处理','tax-crime-defense':'涉税刑事辩护',
              'tax-compliance':'企业税务合规与筹划','cross-border-tax':'跨境税务合规','lawyer':'曾太平律师',
              'referral':'同行合作','faq':'常见问题','blog':'律师专栏','contact':'联系与预约',
              'privacy':'隐私政策','tax-audit-notice-first-step':'收到税务稽查通知书怎么办',
              'virtual-invoice-criminal-risk':'虚开发票刑事风险识别','reconsideration-or-litigation':'税务复议还是诉讼','videos':'律师视频'}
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
              'referral':'Co-Counsel Cooperation','faq':'FAQ','contact':'Contact & Appointment'}
    li = ['<li><a href="/en/">Home</a></li>']
    for i, p in enumerate(parts):
        href = '/en/' + '/'.join(parts[:i+1]) + '/'
        li.append('<li><a href="%s">%s</a></li>' % (href, html.escape(labels.get(p, p))))
    return '<nav class="breadcrumb" aria-label="Breadcrumb"><ol>%s</ol></nav>' % ''.join(li)

HEADER = '''<a class="skip-link" href="#main">跳至正文</a>
<header class="site-header" id="top">
  <div class="header-inner">
    <a class="brand" href="/" aria-label="成都税务律师 首页"><span class="brand-cn">成都税务律师</span><span class="brand-en">CHENGDU · TAX LAW</span></a>
    <nav class="main-nav" aria-label="主导航">
      <a href="/tax-audit/">税务稽查</a><a href="/tax-dispute/">税务争议</a><a href="/tax-crime-defense/">刑事辩护</a><a href="/tax-compliance/">合规筹划</a><a href="/cross-border-tax/">跨境税务</a><a href="/lawyer/">律师介绍</a><a href="/blog/">律师专栏</a><a href="/faq/">常见问题</a><a href="/contact/">联系预约</a>
    </nav>
    <div class="header-actions"><a class="header-phone" href="tel:%s">电话 %s</a><a class="btn btn-copper header-cta" href="/contact/">预约咨询</a></div>
    <button class="menu-toggle" type="button" aria-label="打开菜单" aria-expanded="false" aria-controls="mobileMenu"><span></span><span></span><span></span></button>
  </div>
  <div class="mobile-menu" id="mobileMenu" aria-hidden="true"><nav aria-label="手机导航">
    <a href="/tax-audit/">税务稽查应对</a><a href="/tax-dispute/">税务争议处理</a><a href="/tax-crime-defense/">涉税刑事辩护</a><a href="/tax-compliance/">企业税务合规</a><a href="/cross-border-tax/">跨境税务合规</a><a href="/lawyer/">律师介绍</a><a href="/referral/">同行合作</a><a href="/blog/">律师专栏</a><a href="/faq/">常见问题</a><a href="/contact/">联系预约</a><a href="%%EN_HREF%%" lang="en">EN / English</a>
  </nav><a class="btn btn-copper" href="/contact/">预约咨询</a><a class="mobile-phone" href="tel:%s">电话咨询 %s</a></div>
</header>''' % (PHONE_TEL, PHONE_DISPLAY, PHONE_TEL, PHONE_DISPLAY)

FOOTER = '''<footer class="site-footer">
  <div class="footer-top">
    <div class="footer-col footer-about"><p class="footer-kicker">上海中联（成都）律师事务所</p><p class="footer-name">成都税务律师 · 曾太平</p><p class="review-note">本站内容仅供一般性参考，不构成正式法律意见。</p></div>
    <div class="footer-col"><h2>服务领域</h2><a href="/tax-audit/">税务稽查应对</a><a href="/tax-dispute/">税务争议处理</a><a href="/tax-crime-defense/">涉税刑事辩护</a><a href="/tax-compliance/">企业税务合规与筹划</a><a href="/cross-border-tax/">跨境税务合规</a></div>
    <div class="footer-col"><h2>了解律师</h2><a href="/lawyer/">曾太平律师介绍</a><a href="/referral/">同行合作</a><a href="/faq/">常见问题</a><a href="/contact/">联系与预约</a><a href="/privacy/">隐私政策</a></div>
    <div class="footer-col"><h2>律师专栏</h2><a href="/blog/tax-audit-notice-first-step/">收到税务稽查通知书怎么办</a><a href="/blog/virtual-invoice-criminal-risk/">虚开发票刑事风险识别</a><a href="/blog/reconsideration-or-litigation/">税务复议还是诉讼</a><a href="/blog/">全部文章</a></div>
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
      <a href="/en/tax-audit/">Tax Audit</a><a href="/en/tax-dispute/">Tax Disputes</a><a href="/en/tax-crime-defense/">Criminal Defense</a><a href="/en/tax-compliance/">Compliance</a><a href="/en/cross-border-tax/">Cross-Border</a><a href="/en/lawyer/">The Lawyer</a><a href="/en/faq/">FAQ</a><a href="/en/contact/">Contact</a>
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
    <div class="footer-col"><h2>About</h2><a href="/en/lawyer/">Attorney Zeng Taiping</a><a href="/en/referral/">Co-Counsel Cooperation</a><a href="/en/faq/">FAQ</a><a href="/en/contact/">Contact &amp; Appointment</a><a href="/privacy/" lang="zh-CN">Privacy Policy (中文)</a></div>
    <div class="footer-col"><h2>Articles</h2><p class="footer-note">Professional articles are published in Chinese.</p><a href="/blog/" lang="zh-CN">Read articles (中文)</a></div>
    <div class="footer-col"><h2>Contact</h2><p>License no.: %s</p><p>%s</p><a href="tel:%s">Call %s</a><a href="mailto:%s">%s</a></div>
  </div>
  <div class="footer-bottom"><span>© Chengdu Tax Lawyer · %s · <a class="lang-link" href="%%ZH_HOME%%" lang="zh-CN">中文版</a></span></div>
</footer>
<div class="mobile-action-bar" aria-label="Quick actions"><a href="tel:%s" style="color:#fff!important;font-weight:700!important"><span aria-hidden="true">☎</span>Call</a><a href="/en/contact/#wechat-contact" style="color:#fff!important;font-weight:700!important"><span aria-hidden="true">✚</span>WeChat</a><a href="/en/contact/" style="background:#7a4f20!important;color:#fff!important;font-weight:700!important"><span aria-hidden="true">▣</span>Book Now</a></div>
''' % (LICENSE, ADDRESS, PHONE_TEL, PHONE_DISPLAY_EN, EMAIL, EMAIL, FIRM_EN, PHONE_TEL)

CMS_CATEGORIES = ['稽查应对', '争议救济', '刑事风险', '合规实务', '实务观察']

def article_row_html(a):
    """单条文章列表项。日期永远由 build.py 自动生成，后台无需填写。"""
    date = a.get('date', '') or ''
    date_txt = fmt_date(date) if re.match(r'^\d{4}-\d{2}-\d{2}', date) else date
    return ('<a class="post-row" href="/blog/%s/"><time datetime="%s">%s</time>'
            '<div><h3>%s</h3><p>%s</p></div></a>' % (
                html.escape(a.get('slug', ''), quote=True), html.escape(date, quote=True),
                html.escape(date_txt), html.escape(a.get('title', '')),
                html.escape(a.get('summary', ''))))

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
                '/cross-border-tax/','/lawyer/','/referral/','/faq/','/contact/'}
    return '/en' + rel if rel in en_pages else ''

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
            body = body.replace('{{FAQ_BLOCK}}', faq_html(EN_SERVICE_FAQS[rel]))
        if rel == '/en/faq/':
            for group, anchor in [('audit','AUDIT'), ('dispute','DISPUTE'), ('crime','CRIME'), ('coop','COOP')]:
                items = [(q,a) for g,q,a in EN_GLOBAL_FAQ if g == group]
                body = body.replace('{{FAQ_LIST_%s}}' % anchor, faq_html(items))
    else:
        if rel in SERVICE_FAQS:
            body = body.replace('{{FAQ_BLOCK}}', faq_html(SERVICE_FAQS[rel]))
        if rel == '/faq/':
            for group, anchor in [('稽查','audit'), ('争议','dispute'), ('刑事','crime'), ('合作方式','coop')]:
                items = [(q,a) for g,q,a in GLOBAL_FAQ if g == group]
                body = body.replace('{{FAQ_LIST_%s}}' % anchor.upper(), faq_html(items))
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
    # 发布日期一律由生成器给出；后台不再提供日期字段，也不会留下 {{DATE_TAG}} 占位符。
    date = meta.get('date') or datetime.date.today().isoformat()
    modified = meta.get('modified') or date
    body = body.replace('{{DATE_TAG}}', '<p class="post-meta">曾太平律师 · <time datetime="%s">%s</time> · 更新于 <time datetime="%s">%s</time></p>' % (
        date, fmt_date(date), modified, fmt_date(modified)))
    if '<h1' not in body:
        terms = [] if is_en else ['涉税刑事辩护','企业税务合规与筹划','涉税法律常见问题','跨境税务合规','同行合作',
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
<link rel="stylesheet" href="/assets/style.css?v=34">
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
<script src="/assets/main.js" defer></script>
%s</body>
</html>
''' % (html_lang, html.escape(meta['title']), html.escape(meta['desc']),
       ('<meta name="robots" content="noindex,nofollow">\n' if rel.startswith('/admin') else ''), hreflang, canonical,
       'article' if meta.get('date') else 'website', site_name, html.escape(meta['title']),
       html.escape(meta['desc']), og_url, og_img, html.escape(meta['title']),
       html.escape(meta['desc']), og_img, ld, rel, header, crumb, body, footer, site_stats)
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
                articles.append({'slug': slug, 'file': fn, 'title': meta.get('title', ''), 'date': date,
                                 'category': meta.get('category', ''), 'summary': meta.get('summary', ''),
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

def generated_article_body(article):
    pts = article.get('points', [])
    points_html = ''
    if pts:
        points_html = '<div class="keypoints"><h2>本文要点</h2><ol>%s</ol></div>' % ''.join('<li>%s</li>' % html.escape(str(p)) for p in pts)
    date = article.get('date', '')
    byline = ('<p class="byline">作者：<a href="/lawyer/" style="color:var(--copper-dark)">曾太平律师</a>｜%s。</p>') % FIRM
    related = ('<section class="section-pad"><div class="wrap"><h2>相关服务</h2>'
               '<div class="related-grid"><a class="related-card" href="/tax-audit/"><h3>税务稽查应对</h3>'
               '<p>收到检查通知后的应对步骤与材料清单。</p></a>'
               '<a class="related-card" href="/contact/"><h3>联系律师</h3><p>电话 %s，通常在一个工作日内回复。</p></a>'
               '</div></div></section>') % PHONE_DISPLAY
    body = ('<article class="wrap article">%s<h1>%s</h1><p class="post-meta">曾太平律师 · <time datetime="%s">%s</time> · '
            '%s</p>%s<div class="prose">%s</div>%s</article>%s') % (
        points_html, html.escape(article.get('title', '')), date, fmt_date(date) if date else '',
        html.escape(article.get('category', '')), (('<p class="lead">%s</p>' % html.escape(article.get('summary', ''))) if article.get('summary') else ''),
        article.get('body', ''), byline, related)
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
        PAGES[rel] = dict(
            title=(a.get('title', '')[:26] + '｜成都税务律师 曾太平'),
            desc='成都税务律师曾太平：%s 上海中联（成都）律师事务所。电话 %s。' % (a.get('summary', a.get('title', ''))[:50], PHONE_DISPLAY),
            h1=a.get('title', ''), frag=None, body=generated_article_body(a),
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
<link rel="stylesheet" href="/assets/style.css?v=34">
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
<li><a href="/cross-border-tax/">跨境税务合规</a>：非居民企业与跨境支付</li>
<li><a href="/lawyer/">律师介绍</a>：资质与代表性案例</li>
<li><a href="/faq/">常见问题</a>：稽查、争议、刑事与合作方式</li>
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

## 五项服务
1. 税务稽查应对：收到《税务检查通知书》后，核对检查范围与期限，梳理账册和交易材料，确定陈述申辩与沟通顺序。
2. 税务争议处理：针对《税务处理决定书》《税务行政处罚决定书》，围绕事实认定、计税依据与程序问题组织证据，办理行政复议与行政诉讼。
3. 涉税刑事辩护：针对虚开增值税专用发票、逃税罪、骗取出口退税罪等指控，结合业务流程、票据与人员职责分析证据，依法维护企业与个人的合法权益。
4. 企业税务合规与筹划：梳理交易与票据流程，识别股权转让、税务筹划中的法律风险，提出整改优先级建议。
5. 跨境税务合规：梳理非居民企业税务、跨境支付税务备案与涉外交易申报义务，协助企业留存交易与定价资料。

## 律师资质
曾太平，上海中联（成都）律师事务所律师，中联财税法律专业委员会委员、中国注册税务师协会会员，同时持有税务师与专利代理师资格，执业20年以上。执业证号：%s。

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
    '- 跨境税务合规：%s/cross-border-tax/ — 非居民企业、跨境支付备案与常设机构' % BASE,
    '- 律师介绍：%s/lawyer/ — 资质、专业领域与代表性案例' % BASE,
    '- 同行合作：%s/referral/ — 适合合作的案件类型与分工流程' % BASE,
    '- 常见问题：%s/faq/ — 稽查、争议、刑事与合作方式分组问答' % BASE,
    '- 律师专栏：%s/blog/ — 稽查应对、争议救济、刑事风险、合规实务、实务观察五类文章' % BASE,
    '- 联系预约：%s/contact/ — 表单、电话、微信二维码与办公地址' % BASE,
    '- 隐私政策：%s/privacy/ — 信息收集与使用说明' % BASE,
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
