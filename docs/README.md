<div class="dpr-home-notice-card dpr-home-panel">
  <div class="dpr-home-notice-header dpr-home-panel-header">
    <h3 class="dpr-home-notice-title">公告与更新</h3>
    <a class="dpr-home-notice-tutorial" href="#/tutorial/README">使用教程 <span aria-hidden="true">›</span></a>
  </div>
  <div class="dpr-home-notice-entry">
    <time class="dpr-home-notice-date" datetime="2026-12-15">12.15</time>
    <div>
      <strong class="dpr-home-notice-entry-title">ChemRxiv 预印本源接入 Crossref 实时更新与个人 Supabase 配置向导</strong>
      <span class="dpr-home-notice-entry-summary">修复原 ChemRxiv 第三方镜像停更导致无新论文的问题：现改为通过 Crossref 官方注册数据实时抓取最新预印本（含摘要、版本号与 PDF 链接），并新增 scripts/setup_chemrxiv_supabase.sh 交互式配置向导，可在你的个人 Supabase 中一键建立独立 chemrxiv_papers 表（默认复用 OpenAlex 个人库，保留 365 天）。</span>
    </div>
  </div>
  <div class="dpr-home-notice-entry">
    <time class="dpr-home-notice-date" datetime="2026-12-14">12.14</time>
    <div>
      <strong class="dpr-home-notice-entry-title">论文源新增 ChemRxiv 与 OpenAlex 期刊追踪（默认 11 本化学/综合期刊）</strong>
      <span class="dpr-home-notice-entry-summary">日常订阅论文源新增 ChemRxiv 化学预印本与 OpenAlex 期刊源，all 现覆盖 arXiv、bioRxiv、ChemRxiv 与 OpenAlex。OpenAlex 默认追踪 Nature、Science、JACS、JCTC、JCIM、Nature Chemistry、Nature Communications、Nature Machine Intelligence、PCCP、JPCL、Chemical Science，仅抓取标题、摘要与 DOI 并存储至你的个人 Supabase，支持在 config.yaml 的 openalex.journals 中通过 ISSN 自由增删期刊，可运行 scripts/setup_openalex_supabase.sh 一键完成建库与密钥配置。</span>
    </div>
  </div>
  <div class="dpr-home-notice-entry">
    <time class="dpr-home-notice-date" datetime="2026-12-01">12.01</time>
    <div>
      <strong class="dpr-home-notice-entry-title">精读生成容错升级，拦截「假绿」空壳发布</strong>
      <span class="dpr-home-notice-entry-summary">修复 Summary 模型配置异常导致任务报绿但精读全文 0 篇生成的故障：新增向 Step 4 可用密钥/模型的自动回退，未产出精读正文的论文将真实降级至速读区，并在全批精读生成失败时报错拦截，不再静默发布空壳精读。</span>
    </div>
  </div>
  <div class="dpr-home-site-stats" data-dpr-site-stats hidden aria-live="polite">
    <span>今天有 <strong class="dpr-home-site-stat-value" data-dpr-daily-readers>--</strong> 人在看论文</span>
    <span class="dpr-home-site-stat-separator" aria-hidden="true">·</span>
    <span>昨天有 <strong class="dpr-home-site-stat-value" data-dpr-yesterday-readers>--</strong> 人在看论文</span>
    <span class="dpr-home-site-stat-separator" aria-hidden="true">·</span>
    <span>已有 <strong class="dpr-home-site-stat-value" data-dpr-fork-count>--</strong> 人加入 Daily Paper Reader</span>
    <span class="dpr-home-history">
      <button type="button" class="dpr-home-history-trigger" data-dpr-history-trigger aria-label="查看最近 14 天阅读趋势"><span aria-hidden="true">🔍</span></button>
      <span class="dpr-home-history-popover" data-dpr-history-popover role="tooltip">
        <span class="dpr-home-history-header">近 14 天阅读趋势</span>
        <span class="dpr-home-history-meta">
          <span data-dpr-history-range>--</span>
          <span>峰值 <strong data-dpr-history-peak>--</strong></span>
        </span>
        <span class="dpr-home-history-chart" data-dpr-history-chart></span>
      </span>
    </span>
  </div>
</div>

<div class="dpr-home-dashboard-grid">
<section class="dpr-home-dashboard-card dpr-home-report-card">
  <div class="dpr-home-dashboard-header">
    <div>
      <span class="dpr-home-dashboard-kicker">2026-11-16 ~ 2026-12-15</span>
      <h3 class="dpr-home-dashboard-title">今日汇总</h3>
    </div>
    <strong class="dpr-home-dashboard-count">共 32 篇</strong>
  </div>
  <dl class="dpr-home-dashboard-stats">
    <div class="dpr-home-dashboard-stat"><dt>累计更新</dt><dd>2 次</dd></div>
    <div class="dpr-home-dashboard-stat"><dt>精读</dt><dd>0</dd></div>
    <div class="dpr-home-dashboard-stat"><dt>速读</dt><dd>32</dd></div>
  </dl>
  <p class="dpr-home-dashboard-body">最近更新：2026-12-15 09:55:31 UTC<br>状态：成功</p>
</section>
<section class="dpr-home-dashboard-card dpr-home-brief-card">
  <div class="dpr-home-dashboard-header">
    <div>
      <span class="dpr-home-dashboard-kicker">合并后生成</span>
      <h3 class="dpr-home-dashboard-title">今日简报</h3>
    </div>
    <strong class="dpr-home-dashboard-count">AI</strong>
  </div>
  <div class="dpr-home-dashboard-body">
<p>本期共速读 32 篇论文，主题集中在机器学习原子间势与等变神经网络方向。最值得关注的是满分 10.0 的《Force-Field-Aligned Equivariant Path Complex Neural Networks for Learning Interatomic Potentials》和《Distance-Dependent Angular Resolution for Equivariant Interatomic Potentials》，二者都指向用更贴合物理约束的等变结构提升原子势建模精度。普通读者可先读这两篇的摘要，理解“等变 + 物理先验”这一主线，再按需补看 9.0 分的《Efficient Machine Learning Interatomic Potentials》，了解效率路线。</p>
  </div>
</section>
<section class="dpr-home-dashboard-card dpr-home-deep-card">
  <div class="dpr-home-dashboard-header">
    <div>
      <span class="dpr-home-dashboard-kicker">今日累计</span>
      <h3 class="dpr-home-dashboard-title">精读推荐</h3>
    </div>
    <strong class="dpr-home-dashboard-count">0 篇</strong>
  </div>
  <div class="dpr-home-dashboard-body">
<p class="dpr-home-dashboard-empty">今日暂无推荐。</p>
  </div>

</section>
<section class="dpr-home-dashboard-card dpr-home-skim-card">
  <div class="dpr-home-dashboard-header">
    <div>
      <span class="dpr-home-dashboard-kicker">今日累计</span>
      <h3 class="dpr-home-dashboard-title">速读推荐</h3>
    </div>
    <strong class="dpr-home-dashboard-count">32 篇</strong>
  </div>
  <div class="dpr-home-dashboard-body">
<ul class="dpr-home-dashboard-paper-list"><li><span class="dpr-home-dashboard-paper-title" title="Force-Field-Aligned Equivariant Path Complex Neural Networks for Learning Interatomic Potentials">Force-Field-Aligned Equivariant Path Complex Neural Networks for Learning Interatomic Potentials</span></li><li><span class="dpr-home-dashboard-paper-title" title="Distance-Dependent Angular Resolution for Equivariant Interatomic Potentials">Distance-Dependent Angular Resolution for Equivariant Interatomic Potentials</span></li><li><span class="dpr-home-dashboard-paper-title" title="Efficient Machine Learning Interatomic Potentials">Efficient Machine Learning Interatomic Potentials</span></li></ul>
  </div>
  <div class="dpr-home-dashboard-tags"><span class="dpr-home-dashboard-tag">ml-building <strong>29</strong></span><span class="dpr-home-dashboard-tag">ml-excited <strong>3</strong></span></div>
</section>
</div>

<div class="dpr-home-promo-card dpr-home-panel">
  <div class="dpr-home-panel-header">
    <h3 class="dpr-home-promo-title">社区与支持</h3>
  </div>
  <p class="dpr-home-promo-copy">欢迎通过 Star、Fork、Issue 或 PR 一起完善 Daily Paper Reader。</p>
  <div class="dpr-home-promo-meta">
    <span>QQ群 <strong>583867967</strong></span>
    <span class="dpr-home-promo-separator" aria-hidden="true">·</span>
    <span>已有 <strong>1,641</strong> 人参与交流</span>
  </div>
</div>
