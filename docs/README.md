<div class="dpr-home-notice-card dpr-home-panel">
  <div class="dpr-home-notice-header dpr-home-panel-header">
    <h3 class="dpr-home-notice-title">公告与更新</h3>
    <a class="dpr-home-notice-tutorial" href="#/tutorial/README">使用教程 <span aria-hidden="true">›</span></a>
  </div>
  <div class="dpr-home-notice-entry">
    <time class="dpr-home-notice-date" datetime="2026-12-14">12.14</time>
    <div>
      <strong class="dpr-home-notice-entry-title">论文源新增 ChemRxiv 与 OpenAlex 期刊追踪（Nature / Science / JACS / JCTC）</strong>
      <span class="dpr-home-notice-entry-summary">日常订阅论文源新增 ChemRxiv 化学预印本与 OpenAlex 期刊源，all 现覆盖 arXiv、bioRxiv、ChemRxiv 与 OpenAlex。OpenAlex 默认追踪 Nature、Science、JACS、JCTC，仅抓取标题、摘要与 DOI 并存储至你的个人 Supabase，可运行 scripts/setup_openalex_supabase.sh 一键完成建库与密钥配置。</span>
    </div>
  </div>
  <div class="dpr-home-notice-entry">
    <time class="dpr-home-notice-date" datetime="2026-12-01">12.01</time>
    <div>
      <strong class="dpr-home-notice-entry-title">精读生成容错升级，拦截「假绿」空壳发布</strong>
      <span class="dpr-home-notice-entry-summary">修复 Summary 模型配置异常导致任务报绿但精读全文 0 篇生成的故障：新增向 Step 4 可用密钥/模型的自动回退，未产出精读正文的论文将真实降级至速读区，并在全批精读生成失败时报错拦截，不再静默发布空壳精读。</span>
    </div>
  </div>
  <div class="dpr-home-notice-entry">
    <time class="dpr-home-notice-date" datetime="2026-11-30">11.30</time>
    <div>
      <strong class="dpr-home-notice-entry-title">论文页 AI 对话优化：思考过程可折叠、回复不再被遮挡</strong>
      <span class="dpr-home-notice-entry-summary">修复思考过程无法折叠的问题，点击按钮或标题栏即可展开/收起，正文开始输出时自动折叠思考块；动态适配底部输入框高度并修复自动跟随滚动，流式回答不再被底部对话框挡住。</span>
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
      <span class="dpr-home-dashboard-kicker">2026-12-15</span>
      <h3 class="dpr-home-dashboard-title">今日汇总</h3>
    </div>
    <strong class="dpr-home-dashboard-count">共 8 篇</strong>
  </div>
  <dl class="dpr-home-dashboard-stats">
    <div class="dpr-home-dashboard-stat"><dt>累计更新</dt><dd>2 次</dd></div>
    <div class="dpr-home-dashboard-stat"><dt>精读</dt><dd>4</dd></div>
    <div class="dpr-home-dashboard-stat"><dt>速读</dt><dd>4</dd></div>
  </dl>
  <p class="dpr-home-dashboard-body">最近更新：2026-12-15 04:13:37 UTC<br>状态：成功</p>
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
<p>今日精选8篇，精读4篇、速读4篇，聚焦机器学习原子间势与物理模拟前沿。最值得看的是《Sparse Mixture of Experts for Accelerating Machine-Learned Interatomic Potentials》（9.0/10），以及《Generalizable Physics Simulation through Compositional Energy Minimization》（8.0/10）；此外还有关于钙硅酸盐水合物缺陷误差、固态表面热力学基础势评估，以及在光子处理器上进行分子动力学的工作。普通读者可优先翻看这两篇精读的摘要与结论，关注“加速”和“泛化”两项主题，其余速读篇目按需检索。</p>
  </div>
</section>
<section class="dpr-home-dashboard-card dpr-home-deep-card">
  <div class="dpr-home-dashboard-header">
    <div>
      <span class="dpr-home-dashboard-kicker">今日累计</span>
      <h3 class="dpr-home-dashboard-title">精读推荐</h3>
    </div>
    <strong class="dpr-home-dashboard-count">4 篇</strong>
  </div>
  <div class="dpr-home-dashboard-body">
<ul class="dpr-home-dashboard-paper-list"><li><span class="dpr-home-dashboard-paper-title" title="Sparse Mixture of Experts for Accelerating Machine-Learned Interatomic Potentials">Sparse Mixture of Experts for Accelerating Machine-Learned Interatomic Potentials</span></li><li><span class="dpr-home-dashboard-paper-title" title="Generalizable Physics Simulation through Compositional Energy Minimization">Generalizable Physics Simulation through Compositional Energy Minimization</span></li><li><span class="dpr-home-dashboard-paper-title" title="Hidden Freedom in Machine-Learned Charges: Subsystem Chemical Potential Fixes Charge Transfer">Hidden Freedom in Machine-Learned Charges: Subsystem Chemical Potential Fixes Charge Transfer</span></li></ul>
  </div>
  <div class="dpr-home-dashboard-tags"><span class="dpr-home-dashboard-tag">ml-potential <strong>4</strong></span></div>
</section>
<section class="dpr-home-dashboard-card dpr-home-skim-card">
  <div class="dpr-home-dashboard-header">
    <div>
      <span class="dpr-home-dashboard-kicker">今日累计</span>
      <h3 class="dpr-home-dashboard-title">速读推荐</h3>
    </div>
    <strong class="dpr-home-dashboard-count">4 篇</strong>
  </div>
  <div class="dpr-home-dashboard-body">
<ul class="dpr-home-dashboard-paper-list"><li><span class="dpr-home-dashboard-paper-title" title="Configurational spread and machine-learning potential error in a defective calcium silicate hydrate">Configurational spread and machine-learning potential error in a defective calcium silicate hydrate</span></li><li><span class="dpr-home-dashboard-paper-title" title="Evaluating foundational machine learning interatomic potentials on solid-state surface thermodynamics">Evaluating foundational machine learning interatomic potentials on solid-state surface thermodynamics</span></li><li><span class="dpr-home-dashboard-paper-title" title="Machine-learned molecular dynamics on a photonic processor">Machine-learned molecular dynamics on a photonic processor</span></li></ul>
  </div>
  <div class="dpr-home-dashboard-tags"><span class="dpr-home-dashboard-tag">ml-potential <strong>4</strong></span></div>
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
