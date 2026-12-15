<div class="dpr-home-notice-card dpr-home-panel">
  <div class="dpr-home-notice-header dpr-home-panel-header">
    <h3 class="dpr-home-notice-title">公告与更新</h3>
    <a class="dpr-home-notice-tutorial" href="#/tutorial/README">使用教程 <span aria-hidden="true">›</span></a>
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
