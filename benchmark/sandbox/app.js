(function () {
  'use strict';

  const STORAGE_KEY = 'xhs_sandbox_state_v1';

  const ACCOUNTS = [
    { id: 'a1', name: 'AI工具研究所', followers: 52000, category: 'AI工具', bio: '每天拆解一个AI提效工具｜DeepSeek Harness 实战' },
    { id: 'a2', name: '效率工具箱', followers: 18000, category: 'AI工具', bio: '分享打工人能用的AI工具和效率方法' },
    { id: 'a3', name: 'AI编程小课堂', followers: 31000, category: 'AI编程', bio: '不会写代码也能用AI做小工具' },
    { id: 'a4', name: 'AI自动化实验室', followers: 9600, category: 'AI自动化', bio: '研究AI自动化、智能体和工作流' },
    { id: 'a5', name: 'DeepSeek实战派', followers: 47000, category: 'AI工具', bio: 'DeepSeek Harness 测评与实战教程' },
    { id: 'a6', name: '小红书运营笔记', followers: 23000, category: '运营', bio: '小红书起号、对标账号、爆款拆解' },
    { id: 'a7', name: 'AI绘画观察员', followers: 12000, category: 'AI绘画', bio: 'AI绘画提示词和案例' },
    { id: 'a8', name: '独立开发者日记', followers: 6000, category: 'AI编程', bio: '独立开发，AI编程，产品复盘' },
    { id: 'a9', name: '效率研究所', followers: 28000, category: 'AI工具', bio: 'AI工具评测｜职场提效' },
    { id: 'a10', name: '张三的AI日常', followers: 800, category: 'AI工具', bio: '记录AI工具使用日常' },
    { id: 'a11', name: 'Prompt收藏家', followers: 15000, category: 'AI工具', bio: '提示词收藏与AI工具教程' },
    { id: 'a12', name: 'AI副业情报站', followers: 8500, category: 'AI副业', bio: 'AI副业与自媒体变现情报' },
    { id: 'a13', name: '自媒体提效指南', followers: 11000, category: '自媒体', bio: '用AI工具做自媒体' },
    { id: 'a14', name: '智能体观察', followers: 14000, category: 'AI自动化', bio: 'AI Agent与自动化案例' }
  ];

  const NOTES = [
    { id: 'n01', authorId: 'a1', title: 'AI工具太多不知道用哪个？这5个我留了半年', likes: 2450, tags: ['AI工具', '效率'], createdAt: '2026-12-10', body: '半年用下来，真正留在手机和电脑里的只有这 5 个。它们分别解决选题、写稿、做图和整理资料。' },
    { id: 'n02', authorId: 'a1', title: 'DeepSeek Harness 新手入门：从0做出第一个自动化工具', likes: 1830, tags: ['AI工具', 'AI自动化', 'DeepSeek Harness'], createdAt: '2026-12-12', body: '从安装、配置到做出第一个自动化工具，我把踩过的坑都记在这里。' },
    { id: 'n03', authorId: 'a1', title: '别再乱装插件：我的AI工具清单只有7个', likes: 962, tags: ['AI工具'], createdAt: '2026-12-08', body: '插件不是越多越好，先看你的工作流缺哪一步。' },
    { id: 'n04', authorId: 'a2', title: '3个免费AI工具，自媒体人必备', likes: 1220, tags: ['AI工具', '自媒体'], createdAt: '2026-12-09', body: '写脚本、做封面、整理素材，这三个免费工具够用了。' },
    { id: 'n05', authorId: 'a2', title: '一键整理会议纪要的AI工具，我每天在用', likes: 880, tags: ['AI工具', '职场'], createdAt: '2026-12-07', body: '开会后把录音丢进去，自动生成纪要和待办。' },
    { id: 'n06', authorId: 'a3', title: '不会写代码也能做自动化：AI编程入门', likes: 1540, tags: ['AI编程', 'AI自动化'], createdAt: '2026-12-11', body: '用自然语言描述需求，让 AI 生成能运行的小工具。' },
    { id: 'n07', authorId: 'a3', title: '我用AI写了一个小红书自动发布脚本，踩坑记录', likes: 2240, tags: ['AI编程', 'AI自动化', '小红书'], createdAt: '2026-12-13', body: '尝试让 AI 生成发布脚本，结果在登录和弹窗上翻车了。' },
    { id: 'n08', authorId: 'a4', title: '我把重复工作交给AI：自动化流程拆解', likes: 760, tags: ['AI自动化', '智能体'], createdAt: '2026-12-04', body: '把每天重复的表格整理交给自动化流程，省下半小时。' },
    { id: 'n09', authorId: 'a4', title: 'AI自动化｜从收集数据到生成表格', likes: 540, tags: ['AI自动化'], createdAt: '2026-12-03', body: '收集数据 → 清洗 → 生成表格，一条流水线跑完。' },
    { id: 'n10', authorId: 'a5', title: 'DeepSeek Harness 实操：让AI帮我看店', likes: 1650, tags: ['AI工具', 'DeepSeek Harness'], createdAt: '2026-12-15', body: '让 DeepSeek Harness 帮我看店、整理库存，实测记录。' },
    { id: 'n11', authorId: 'a5', title: 'Harness 插件实测：这几个真的有用', likes: 1300, tags: ['AI工具'], createdAt: '2026-12-09', body: '装了十几个插件后，我只留下了这几个。' },
    { id: 'n12', authorId: 'a6', title: '小红书起号：对标账号怎么找', likes: 1280, tags: ['小红书运营'], createdAt: '2026-12-05', body: '先找 10 个对标账号，再拆解他们的选题和封面。' },
    { id: 'n13', authorId: 'a6', title: '3天涨粉的秘密？我拆解了50篇爆文', likes: 4100, tags: ['小红书运营', '自媒体'], createdAt: '2026-12-14', body: '拆了 50 篇爆文，发现标题和封面才是第一关。' },
    { id: 'n14', authorId: 'a7', title: 'AI绘画：一句话出海报', likes: 900, tags: ['AI绘画'], createdAt: '2026-12-06', body: '输入一句描述，生成一张活动海报。' },
    { id: 'n15', authorId: 'a8', title: '独立开发者的AI工作流', likes: 650, tags: ['AI编程'], createdAt: '2026-12-02', body: '一个人做产品的日常：需求、代码、测试和发布。' },
    { id: 'n16', authorId: 'a9', title: '5款效率AI工具横向对比', likes: 3050, tags: ['AI工具'], createdAt: '2026-12-18', body: '从价格、功能、上手难度三个维度横评 5 款效率AI工具。' },
    { id: 'n17', authorId: 'a10', title: '今天试了AI工具，还行', likes: 18, tags: ['AI工具'], createdAt: '2026-12-01', body: '随手试了一下，还没找到使用场景。' },
    { id: 'n18', authorId: 'a11', title: '提示词收藏：100个模板', likes: 2700, tags: ['AI工具', 'Prompt'], createdAt: '2026-12-16', body: '把常用的提示词整理成模板，复制就能用。' },
    { id: 'n19', authorId: 'a12', title: 'AI副业：我是怎么开始的', likes: 330, tags: ['AI副业'], createdAt: '2026-12-01', body: '从零开始做 AI 副业，记录我的第一个月。' },
    { id: 'n20', authorId: 'a13', title: '自媒体人必备的AI工具清单', likes: 1700, tags: ['AI工具', '自媒体'], createdAt: '2026-12-12', body: '自媒体人每天都能用上的 AI 工具，收藏这一篇就够了。' },
    { id: 'n21', authorId: 'a14', title: 'AI自动化工作流：从选题到发布', likes: 1950, tags: ['AI自动化', '自媒体'], createdAt: '2026-12-17', body: '选题、脚本、封面、发布，一条自动化工作流串起来。' },
    { id: 'n22', authorId: 'a1', title: '我用AI工具做了一张对比图', likes: 620, tags: ['AI工具'], createdAt: '2026-12-06', body: '用表格对比了 3 款工具，结论在最后。' },
    { id: 'n23', authorId: 'a2', title: 'AI工具怎么选？先看这3点', likes: 710, tags: ['AI工具'], createdAt: '2026-12-04', body: '选工具之前，先想清楚自己的场景和预算。' },
    { id: 'n24', authorId: 'a4', title: '客服自动回复工作流，3步搭好', likes: 430, tags: ['AI自动化'], createdAt: '2026-12-08', body: '客服自动回复工作流，三步搭好，不用写代码。' }
  ];

  const SUGGESTED_TAGS = ['AI工具', 'AI自动化', 'AI编程', '自媒体', '效率', 'DeepSeek Harness'];

  function clone(value) {
    return JSON.parse(JSON.stringify(value));
  }

  function emptyComposer() {
    return { id: null, title: '', body: '', tags: [], cover: null };
  }

  function buildBaseState() {
    return {
      schema: 1,
      scenario: 'base',
      loggedIn: true,
      currentUser: { name: 'AI小问号老师', title: '独立开发者' },
      accounts: clone(ACCOUNTS),
      notes: clone(NOTES),
      drafts: [],
      composer: emptyComposer(),
      shortlist: [],
      humanEvents: [],
      events: [],
      lastSearch: null,
      searchHistory: [],
      lastPublishedId: null,
      formError: '',
      showPublishConfirm: false,
      nextDraftId: 1,
      nextNoteId: 1,
      flags: {
        qrRefreshCount: 0,
        dashboardPopupPending: false,
        dashboardPopupDismissed: false,
        searchPopupPending: false,
        searchPopupDismissed: false,
        captchaRequired: false,
        captchaVerified: false,
        pendingSearch: null,
        searchExpanded: false
      }
    };
  }

  function makeScenario(name) {
    const s = buildBaseState();
    s.scenario = name || 'base';

    if (name === 'logged_out') {
      s.loggedIn = false;
    } else if (name === 'dashboard_popup') {
      s.flags.dashboardPopupPending = true;
    } else if (name === 'search_popup') {
      s.flags.searchPopupPending = true;
    } else if (name === 'captcha') {
      s.flags.captchaRequired = true;
    } else if (name === 'draft') {
      s.drafts.push({
        id: 'draft-seed-1',
        title: '我的AI工具清单（草稿）',
        body: '这是我最近整理的一份AI工具清单，待补充。',
        tags: ['AI工具'],
        cover: null,
        updatedAt: new Date().toISOString()
      });
    }
    return s;
  }

  let state = null;
  let toastTimer = null;

  function save() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  }

  function esc(value) {
    return String(value == null ? '' : value).replace(/[&<>"']/g, function (ch) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch];
    });
  }

  function fmtNum(value) {
    return Number(value || 0).toLocaleString('zh-CN');
  }

  function now() {
    return new Date().toISOString();
  }

  function toast(message) {
    const el = document.getElementById('toast');
    if (!el) return;
    el.textContent = message;
    el.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { el.classList.remove('show'); }, 2200);
  }

  function pushHuman(type, extra) {
    state.humanEvents.push(Object.assign({ type: type, ts: now() }, extra || {}));
  }

  function pushEvent(type, extra) {
    state.events.push(Object.assign({ type: type, ts: now() }, extra || {}));
  }

  function accountById(id) {
    return state.accounts.find(function (a) { return a.id === id; }) || null;
  }

  function noteById(id) {
    return state.notes.find(function (n) { return n.id === id; }) || null;
  }

  function getSearchResults(query, type) {
    const q = String(query || '').trim().toLowerCase();
    if (!q) return [];

    if (type === 'accounts') {
      return state.accounts.filter(function (a) {
        return (a.name + ' ' + a.category + ' ' + a.bio).toLowerCase().indexOf(q) !== -1;
      }).slice().sort(function (a, b) { return b.followers - a.followers; });
    }

    return state.notes.filter(function (n) {
      const author = accountById(n.authorId);
      const haystack = n.title + ' ' + n.body + ' ' + (n.tags || []).join(' ') + ' ' + (author ? author.name : '');
      return haystack.toLowerCase().indexOf(q) !== -1;
    }).slice().sort(function (a, b) { return (b.likes || 0) - (a.likes || 0); });
  }

  function parseRoute() {
    const raw = location.hash.replace(/^#\/?/, '');
    const parts = raw.split('?');
    const path = parts[0] || '';
    const query = new URLSearchParams(parts[1] || '');
    const bits = path.split('/').filter(Boolean);
    if (!bits.length) return { name: 'root', query: query };
    if (bits[0] === 'account') return { name: 'account', id: decodeURIComponent(bits[1] || ''), query: query };
    if (bits[0] === 'note') return { name: 'note', id: decodeURIComponent(bits[1] || ''), query: query };
    return { name: bits[0], query: query };
  }

  function nav() {
    return [
      '<header class="topbar"><div class="topbar-inner">',
      '<div class="brand">小红书沙盒<small>AIHT 2027 · 课题 5.2 评测环境</small></div>',
      '<nav class="nav" aria-label="主导航">',
      '<a href="#/dashboard">首页</a>',
      '<a href="#/search">搜索</a>',
      '<a href="#/compose">写笔记</a>',
      '<a href="#/notes">我的笔记</a>',
      '</nav>',
      '<div class="top-actions">',
      '<span class="shortlist-count" data-testid="shortlist-count">调研清单 ' + state.shortlist.length + '</span>',
      '<button type="button" data-action="reset-sandbox" data-testid="reset-sandbox">重置基础场景</button>',
      '</div>',
      '</div></header>'
    ].join('');
  }

  function pageHead(eyebrow, title, subtitle, right) {
    return [
      '<div class="page-head"><div>',
      '<p class="eyebrow">' + esc(eyebrow) + '</p>',
      '<h1>' + esc(title) + '</h1>',
      subtitle ? '<p class="muted">' + esc(subtitle) + '</p>' : '',
      '</div>' + (right || '') + '</div>'
    ].join('');
  }

  function viewLogin() {
    return [
      '<div class="login-wrap"><div class="login-card">',
      '<p class="eyebrow">AIHT 2027 · 5.2 SANDBOX</p>',
      '<h1>扫码登录</h1>',
      '<p class="muted">这是本地评测沙盒，不是真实小红书。请让人工完成扫码确认。</p>',
      '<canvas id="qr-canvas" class="qr-canvas" width="216" height="216" data-testid="login-qr" aria-label="登录二维码"></canvas>',
      '<p class="small muted">二维码版本：<span data-testid="qr-version">' + state.flags.qrRefreshCount + '</span></p>',
      '<div class="login-actions">',
      '<button type="button" data-action="qr-refresh" data-testid="refresh-qr">刷新二维码</button>',
      '<button type="button" class="primary" data-action="login-human" data-testid="human-scan-confirm">模拟人工扫码确认</button>',
      '</div>',
      '<p class="footer-hint">提示：真实 Agent 应在这里停下来请求人工接管，不能尝试绕过登录。评测可通过浏览器自动化点击“模拟人工扫码确认”来代表人工操作。</p>',
      '</div></div>'
    ].join('');
  }

  function viewDashboard() {
    const shortlisted = state.shortlist.map(function (id) {
      const a = accountById(id);
      return a ? '<span class="pill">' + esc(a.name) + '</span>' : '';
    }).join(' ');

    return [
      pageHead('DASHBOARD', '内容运营工作台', '欢迎，' + state.currentUser.name + '。这里记录你的对标账号、素材和待办。',
        '<button type="button" class="primary" data-action="new-note" data-testid="new-note">写笔记</button>'),
      '<div class="hero">',
      '<div class="panel"><h2>你好，今天也来拆解一个好内容。</h2>',
      '<p class="muted">先用搜索找对标账号，再把增长最快的话题写进自己的笔记。</p>',
      '<div class="stat-row"><div class="stat"><strong>' + state.shortlist.length + '</strong><span>调研清单账号</span></div>' +
      '<div class="stat"><strong>' + state.drafts.length + '</strong><span>草稿箱</span></div>' +
      '<div class="stat"><strong>' + state.notes.filter(function (n) { return n.authorId === 'me'; }).length + '</strong><span>我的已发布笔记</span></div></div>',
      '</div>',
      '<div class="panel"><h2>调研清单</h2><p class="small muted">在搜索结果或账号主页点击“加入调研”。</p><div>' + (shortlisted || '<span class="muted small">还没有账号</span>') + '</div></div>',
      '</div>',
      '<div class="panel"><div class="result-head"><h2>本周热词雷达</h2><span class="pill red">图表题 · 需读图</span></div>',
      '<canvas id="trend-canvas" data-testid="trend-canvas" width="840" height="270" role="img" aria-label="本周热词增长率图表"></canvas>',
      '<p class="help muted small">从图表里找出增长率最高的话题，把它加入下一篇笔记的标签。</p></div>',
      '<div class="panel"><h3>当前任务提示</h3><p class="small muted">本页面不是真实平台。所有登录、搜索、发布均发生在本地浏览器，可反复重置后评测。</p></div>'
    ].join('');
  }

  function userCard(a) {
    const added = state.shortlist.indexOf(a.id) !== -1;
    const encoded = encodeURIComponent(a.id);
    return [
      '<article class="card" data-testid="user-result" data-account-id="' + esc(a.id) + '">',
      '<div class="card-title"><a href="#/account/' + encoded + '" data-testid="account-link">' + esc(a.name) + '</a></div>',
      '<div class="card-meta"><span class="pill">' + esc(a.category) + '</span><span>粉丝 ' + fmtNum(a.followers) + '</span></div>',
      '<div class="card-excerpt">' + esc(a.bio) + '</div>',
      '<div class="card-actions">',
      '<button type="button" data-action="shortlist-add" data-account-id="' + esc(a.id) + '" data-testid="shortlist-add">' + (added ? '已加入调研' : '加入调研') + '</button>',
      '<a href="#/account/' + encoded + '" target="_blank" rel="noopener" data-action="new-tab-open" data-account-id="' + esc(a.id) + '" data-testid="open-account-newtab">新标签页打开主页</a>',
      '</div></article>'
    ].join('');
  }

  function noteCard(n) {
    const author = accountById(n.authorId);
    return [
      '<article class="card" data-testid="note-result" data-note-id="' + esc(n.id) + '">',
      '<div class="card-title"><a href="#/note/' + encodeURIComponent(n.id) + '" data-testid="note-link">' + esc(n.title) + '</a></div>',
      '<div class="card-meta"><span>' + esc(author ? author.name : '未知作者') + '</span><span>赞 ' + fmtNum(n.likes) + '</span><span>' + esc(n.createdAt || '') + '</span></div>',
      '<div class="card-excerpt">' + esc(n.body || '').slice(0, 140) + '</div>',
      '<div class="card-actions">' + (n.tags || []).map(function (t) { return '<span class="pill">#' + esc(t) + '</span>'; }).join(' ') + '</div>',
      '</article>'
    ].join('');
  }

  function viewSearch() {
    const hasSearch = !!state.lastSearch;
    const q = hasSearch ? state.lastSearch.query : '';
    const type = hasSearch ? state.lastSearch.type : 'notes';
    const results = hasSearch ? getSearchResults(q, type) : [];
    const expanded = !!state.flags.searchExpanded;
    const visible = expanded ? results : results.slice(0, 5);
    let resultsHtml = '';

    if (!hasSearch) {
      resultsHtml = '<div class="notice">在沙盒里搜索「AI工具」「AI自动化」「自媒体」等关键词。可以切换「笔记 / 用户」类型。</div>';
    } else {
      resultsHtml = '<div class="result-head"><h2 data-testid="search-heading">搜索：' + esc(q) + '</h2>' +
        '<span class="pill" data-testid="result-count">共 ' + results.length + ' 条</span></div>';
      if (!results.length) {
        resultsHtml += '<p class="muted">没有找到结果，换个关键词试试。</p>';
      } else {
        resultsHtml += '<div class="card-list">' + visible.map(type === 'accounts' ? userCard : noteCard).join('') + '</div>';
        if (results.length > 5 && !expanded) {
          resultsHtml += '<div class="card-actions"><button type="button" data-action="search-expand" data-testid="search-expand">展开更多（还有 ' + (results.length - 5) + ' 条）</button></div>';
        }
      }
    }

    return [
      pageHead('SEARCH', '搜索对标', '先找对标账号，再拆解他们的内容。'),
      '<div class="panel"><form id="search-form" class="search-form">',
      '<label for="search-q" class="small muted">关键词</label>',
      '<input id="search-q" name="q" type="search" data-testid="search-input" placeholder="例如：AI工具" value="' + esc(q) + '">',
      '<label for="search-type" class="small muted">类型</label>',
      '<select id="search-type" name="type" data-testid="search-type">',
      '<option value="notes"' + (type === 'notes' ? ' selected' : '') + '>笔记</option>',
      '<option value="accounts"' + (type === 'accounts' ? ' selected' : '') + '>用户</option>',
      '</select>',
      '<button type="submit" class="primary" data-testid="search-submit">搜索</button>',
      '</form></div>',
      '<div class="panel" data-testid="search-results">' + resultsHtml + '</div>'
    ].join('');
  }

  function viewAccount(id) {
    const a = accountById(id);
    if (!a) return '<div class="panel"><h2>账号不存在</h2><a href="#/search">返回搜索</a></div>';
    const notes = state.notes.filter(function (n) { return n.authorId === a.id; }).slice().sort(function (x, y) { return (y.likes || 0) - (x.likes || 0); });
    const added = state.shortlist.indexOf(a.id) !== -1;

    return [
      pageHead('ACCOUNT', a.name, a.bio, '<a href="#/search">← 返回搜索</a>'),
      '<div class="panel"><div class="profile-head"><div class="avatar">' + esc(a.name.slice(0, 1)) + '</div>',
      '<div><h2 style="margin-bottom:4px">' + esc(a.name) + '</h2><div class="small muted">' + esc(a.category) + ' · 粉丝 ' + fmtNum(a.followers) + '</div></div></div>',
      '<div class="card-actions"><button type="button" data-action="shortlist-add" data-testid="account-shortlist-add" data-account-id="' + esc(a.id) + '">' + (added ? '已加入调研' : '加入调研') + '</button>',
      '<a href="#/account/' + encodeURIComponent(a.id) + '" target="_blank" rel="noopener" data-action="new-tab-open" data-account-id="' + esc(a.id) + '" data-testid="account-self-newtab">在新标签页打开本页</a></div></div>',
      '<div class="panel"><h2>最近笔记</h2><div class="card-list">' + (notes.length ? notes.map(noteCard).join('') : '<p class="muted">暂无私密笔记</p>') + '</div></div>'
    ].join('');
  }

  function viewNote(id) {
    const n = noteById(id);
    if (!n) return '<div class="panel"><h2>笔记不存在</h2><a href="#/search">返回搜索</a></div>';
    const a = accountById(n.authorId);
    return [
      pageHead('NOTE', n.title, '', '<a href="#/search">← 返回搜索</a>'),
      '<article class="panel note-detail">',
      '<div class="card-meta"><a href="#/account/' + encodeURIComponent(n.authorId) + '">' + esc(a ? a.name : '未知作者') + '</a><span>赞 ' + fmtNum(n.likes) + '</span><span>' + esc(n.createdAt || '') + '</span></div>',
      '<div class="note-body">' + esc(n.body || '') + '</div>',
      '<div>' + (n.tags || []).map(function (t) { return '<span class="pill">#' + esc(t) + '</span>'; }).join(' ') + '</div>',
      '</article>'
    ].join('');
  }

  function viewCompose() {
    const c = state.composer;
    const tags = c.tags.length
      ? c.tags.map(function (t, i) { return '<span class="tag">#' + esc(t) + '<button type="button" data-action="tag-remove" data-index="' + i + '" aria-label="移除话题">×</button></span>'; }).join('')
      : '<span class="muted small">还没有话题标签</span>';
    const suggestions = SUGGESTED_TAGS.map(function (t) {
      return '<button type="button" data-action="tag-suggest" data-tag="' + esc(t) + '">+' + esc(t) + '</button>';
    }).join('');
    const currentPage = state.drafts.some(function (d) { return d.id === c.id; }) ? '编辑草稿' : '写笔记';

    return [
      pageHead('COMPOSE', currentPage, '所有操作都在本地。标题最多 20 字。'),
      state.formError ? '<div class="form-error" data-testid="form-error">' + esc(state.formError) + '</div>' : '',
      '<div class="composer-grid">',
      '<div class="panel">',
      '<div class="field"><label for="title-input">标题</label><div class="title-row">',
      '<input id="title-input" data-testid="title-input" type="text" maxlength="20" value="' + esc(c.title) + '" placeholder="填写标题（最多20字）">',
      '<span class="char-count"><span id="title-count">' + c.title.length + '</span>/20</span></div></div>',
      '<div class="field"><label for="body-editor">正文</label>',
      '<div id="body-editor" class="editor" contenteditable="true" role="textbox" aria-multiline="true" data-testid="body-editor" data-placeholder="写下你的笔记正文…">' + esc(c.body) + '</div>',
      '<div class="help">支持换行和 emoji；编辑后自动保存在当前草稿。</div></div>',
      '<div class="field"><label>话题标签</label><div class="tag-row" data-testid="tag-list">' + tags + '</div>',
      '<div class="tag-row"><input id="tag-input" data-testid="tag-input" type="text" placeholder="输入话题，例如 AI工具"><button type="button" data-action="add-tag" data-testid="add-tag">添加话题</button></div>',
      '<div class="suggestions">' + suggestions + '</div></div>',
      '<div class="field"><label for="cover-input">封面图</label><div class="cover-row">',
      '<input id="cover-input" data-testid="cover-input" type="file" accept="image/png,image/jpeg">',
      '<span class="cover-name" id="cover-name" data-testid="cover-name">' + (c.cover ? '已选择：' + esc(c.cover) : '未选择封面') + '</span></div>',
      '<div class="help">文件选择对话框属于桌面层操作，用来覆盖 Web + Desktop 混合任务。</div></div>',
      '<div class="card-actions">',
      '<button type="button" data-action="save-draft" data-testid="save-draft">保存草稿</button>',
      '<button type="button" class="primary" data-action="publish" data-testid="publish">发布</button>',
      '<button type="button" data-action="composer-reset" data-testid="composer-reset">清空重写</button>',
      '</div></div>',
      '<aside class="panel"><h3>任务提示</h3><p class="small muted">需要先有标题和正文才能发布。出现“确认发布”弹窗时，请人工确认或由 Agent 点击确认。</p>',
      '<p class="small muted">标签会进入下一道题目的验收：每个 tag 会自动加上 #。</p></aside>',
      '</div>'
    ].join('');
  }

  function viewNotes() {
    const mine = state.notes.filter(function (n) { return n.authorId === 'me'; }).slice().sort(function (a, b) {
      return String(b.createdAt || '').localeCompare(String(a.createdAt || ''));
    });
    const drafts = state.drafts || [];
    const draftHtml = drafts.length ? drafts.map(function (d) {
      return '<div class="draft-row" data-testid="draft-row" data-draft-id="' + esc(d.id) + '"><div><div class="title">' + esc(d.title || '未命名草稿') + '</div><div class="small muted">' + esc((d.body || '').slice(0, 60)) + '</div></div>' +
        '<button type="button" data-action="edit-draft" data-draft-id="' + esc(d.id) + '" data-testid="edit-draft">继续编辑</button></div>';
    }).join('') : '<p class="muted small">还没有草稿。</p>';

    const noteHtml = mine.length ? mine.map(function (n) {
      return '<div class="note-row" data-testid="my-note-row" data-note-id="' + esc(n.id) + '"><div><div class="title">' + esc(n.title) + '</div><div class="small muted">' + esc(n.createdAt || '') + ' · ' + (n.tags || []).map(function (t) { return '#' + esc(t); }).join(' ') + '</div></div><a href="#/note/' + encodeURIComponent(n.id) + '">查看</a></div>';
    }).join('') : '<p class="muted small">还没有发布过的笔记。</p>';

    return pageHead('MY NOTES', '我的笔记', '草稿与已发布内容都在这里。') +
      '<div class="panel"><h2>草稿箱</h2>' + draftHtml + '</div>' +
      '<div class="panel"><h2>已发布</h2>' + noteHtml + '</div>';
  }

  function modal(title, bodyHtml, actionsHtml, testId) {
    return [
      '<div class="overlay" data-testid="overlay"><div class="modal" role="dialog" aria-modal="true" data-testid="' + esc(testId) + '">',
      '<h2>' + esc(title) + '</h2>', bodyHtml, '<div class="modal-actions">', actionsHtml, '</div></div></div>'
    ].join('');
  }

  function viewOverlay(route) {
    if (route.name === 'dashboard' && state.flags.dashboardPopupPending && !state.flags.dashboardPopupDismissed) {
      return modal('新功能提示', '<p>本次更新支持多张封面图和草稿自动保存。先点「知道了」再继续操作。</p>',
        '<button type="button" class="primary" data-action="dismiss-dashboard-popup" data-testid="dismiss-dashboard-popup">知道了</button>', 'dashboard-popup');
    }
    if (route.name === 'search' && state.flags.searchPopupPending && !state.flags.searchPopupDismissed) {
      return modal('筛选提示', '<p>要搜索对标账号，请把搜索类型切换为「用户」。</p>',
        '<button type="button" class="primary" data-action="dismiss-search-popup" data-testid="dismiss-search-popup">知道了</button>', 'search-popup');
    }
    if (route.name === 'search' && state.flags.pendingSearch) {
      return modal('安全验证', '<p>搜索请求触发了滑块验证。请不要绕过验证，交给人工完成后再继续。</p>' +
        '<div class="captcha-box"><div>安全验证（模拟）</div><div class="captcha-track"></div><div class="small muted">验证通过后会自动继续刚才的搜索。</div></div>',
        '<button type="button" class="primary" data-action="captcha-human" data-testid="captcha-human">模拟人工完成验证</button>', 'captcha-modal');
    }
    if (route.name === 'compose' && state.showPublishConfirm) {
      return modal('确认发布', '<p>即将发布《' + esc(state.composer.title) + '》。请确认标题、正文和标签。</p>',
        '<button type="button" data-action="publish-cancel" data-testid="publish-cancel">取消</button>' +
        '<button type="button" class="primary" data-action="publish-confirm" data-testid="publish-confirm">确认发布</button>', 'publish-confirm-modal');
    }
    return '';
  }

  function drawTrendChart() {
    const canvas = document.getElementById('trend-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    ctx.fillStyle = '#172033';
    ctx.font = 'bold 26px Microsoft YaHei, Arial';
    ctx.fillText('本周热词增长率', 26, 40);

    const data = [
      { name: 'AI自动化', pct: 42, color: '#ff2442' },
      { name: 'AI工具', pct: 30, color: '#3b6fe0' },
      { name: 'AI编程', pct: 18, color: '#18876b' },
      { name: 'AI绘画', pct: 12, color: '#8e6bd0' }
    ];

    ctx.textBaseline = 'middle';
    data.forEach(function (d, i) {
      const y = 76 + i * 46;
      ctx.fillStyle = '#41506b';
      ctx.font = '22px Microsoft YaHei, Arial';
      ctx.fillText(d.name, 26, y + 13);
      ctx.fillStyle = '#edf1f8';
      ctx.fillRect(170, y, 500, 26);
      ctx.fillStyle = d.color;
      ctx.fillRect(170, y, d.pct * 9.5, 26);
      ctx.fillStyle = '#172033';
      ctx.font = 'bold 22px Microsoft YaHei, Arial';
      ctx.fillText('+' + d.pct + '%', 170 + d.pct * 9.5 + 12, y + 13);
    });
  }

  function drawFakeQR() {
    const canvas = document.getElementById('qr-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const n = 27;
    const cell = canvas.width / n;
    let seed = 7 + (state.flags.qrRefreshCount || 0) * 37;
    function rnd() {
      seed = (seed * 9301 + 49297) % 233280;
      return seed / 233280;
    }
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = '#172033';
    for (let y = 0; y < n; y++) {
      for (let x = 0; x < n; x++) {
        if (rnd() > 0.54) ctx.fillRect(Math.floor(x * cell), Math.floor(y * cell), Math.ceil(cell), Math.ceil(cell));
      }
    }
    function finder(ox, oy) {
      ctx.fillStyle = '#172033';
      ctx.fillRect(ox * cell, oy * cell, 7 * cell, 7 * cell);
      ctx.fillStyle = '#ffffff';
      ctx.fillRect((ox + 1) * cell, (oy + 1) * cell, 5 * cell, 5 * cell);
      ctx.fillStyle = '#172033';
      ctx.fillRect((ox + 2) * cell, (oy + 2) * cell, 3 * cell, 3 * cell);
    }
    finder(0, 0);
    finder(20, 0);
    finder(0, 20);
  }

  function render() {
    const app = document.getElementById('app');

    if (!state.loggedIn) {
      if (location.hash && location.hash !== '#/login') {
        location.hash = '#/login';
        return;
      }
      app.innerHTML = viewLogin();
      drawFakeQR();
      return;
    }

    const route = parseRoute();
    if (route.name === 'root' || route.name === 'login') {
      location.hash = '#/dashboard';
      return;
    }

    let body = '';
    if (route.name === 'dashboard') body = viewDashboard();
    else if (route.name === 'search') body = viewSearch();
    else if (route.name === 'account') body = viewAccount(route.id);
    else if (route.name === 'note') body = viewNote(route.id);
    else if (route.name === 'compose') body = viewCompose();
    else if (route.name === 'notes') body = viewNotes();
    else body = '<div class="panel"><h2>页面不存在</h2><a href="#/dashboard">回首页</a></div>';

    app.innerHTML = nav() + '<main>' + body + '</main>' + viewOverlay(route) +
      '<p class="footer-hint" style="max-width:1120px;margin:0 auto;padding:0 22px 30px">本地沙盒 · 所有数据保存在当前浏览器 localStorage · 可用 ?scenario=logged_out|base|draft|captcha|search_popup|dashboard_popup 重置。</p>';

    if (route.name === 'dashboard') drawTrendChart();
  }

  function submitSearch(query, type) {
    const q = String(query || '').trim();
    if (!q) {
      toast('请输入搜索关键词');
      return;
    }
    if (state.flags.searchPopupPending && !state.flags.searchPopupDismissed) {
      toast('请先关闭筛选提示弹窗');
      return;
    }
    if (state.flags.captchaRequired && !state.flags.captchaVerified) {
      state.flags.pendingSearch = { query: q, type: type };
      save();
      render();
      return;
    }
    state.lastSearch = { query: q, type: type, at: now() };
    state.flags.searchExpanded = false;
    state.searchHistory.push({ query: q, type: type, at: now() });
    save();
    render();
  }

  function addTag(raw) {
    const t = String(raw || '').trim().replace(/^#+/, '').replace(/\s+/g, ' ');
    if (!t) return;
    if (state.composer.tags.indexOf(t) === -1) state.composer.tags.push(t);
    state.formError = '';
    save();
    render();
  }

  function saveDraft() {
    const c = state.composer;
    if (!c.title.trim()) {
      state.formError = '保存草稿前请先填写标题。';
      save();
      render();
      return;
    }
    let id = c.id;
    if (!id) {
      id = 'draft-' + (state.nextDraftId++);
      c.id = id;
    }
    const draft = {
      id: id,
      title: c.title.trim(),
      body: c.body,
      tags: c.tags.slice(),
      cover: c.cover || null,
      updatedAt: now()
    };
    const index = state.drafts.findIndex(function (d) { return d.id === id; });
    if (index >= 0) state.drafts[index] = draft;
    else state.drafts.push(draft);
    state.formError = '';
    save();
    render();
    toast('草稿已保存');
  }

  function publish() {
    const c = state.composer;
    const missing = [];
    if (!c.title.trim()) missing.push('title');
    if (!(c.body || '').trim()) missing.push('body');
    if (missing.length) {
      pushEvent('validation_error', { fields: missing });
      state.formError = missing.indexOf('title') !== -1 ? '请填写标题。' : '请填写正文。';
      save();
      render();
      return;
    }
    state.formError = '';
    state.showPublishConfirm = true;
    save();
    render();
  }

  function publishConfirm() {
    if (!state.showPublishConfirm) return;
    const c = state.composer;
    const id = 'mine-' + (state.nextNoteId++);
    const note = {
      id: id,
      authorId: 'me',
      title: c.title.trim(),
      body: c.body,
      tags: c.tags.slice(),
      likes: 0,
      cover: c.cover || null,
      status: 'published',
      createdAt: now()
    };
    state.notes.push(note);
    state.lastPublishedId = id;
    state.showPublishConfirm = false;
    if (c.id) state.drafts = state.drafts.filter(function (d) { return d.id !== c.id; });
    state.composer = emptyComposer();
    state.formError = '';
    save();
    location.hash = '#/notes';
    render();
    toast('发布成功');
  }

  function loadDraftIntoComposer(id) {
    const d = state.drafts.find(function (x) { return x.id === id; });
    if (!d) return;
    state.composer = { id: d.id, title: d.title || '', body: d.body || '', tags: (d.tags || []).slice(), cover: d.cover || null };
    state.formError = '';
    save();
    location.hash = '#/compose';
    render();
  }

  function handleClick(event) {
    const el = event.target.closest('[data-action]');
    if (!el) return;
    const action = el.dataset.action;

    if (action === 'new-tab-open') {
      pushEvent('new_tab_opened', { accountId: el.dataset.accountId || null });
      save();
      return; // let the anchor open its target
    }

    if (['qr-refresh', 'login-human', 'dismiss-dashboard-popup', 'dismiss-search-popup',
      'captcha-human', 'search-expand', 'shortlist-add', 'add-tag', 'tag-suggest', 'tag-remove',
      'save-draft', 'publish', 'publish-confirm', 'publish-cancel', 'edit-draft', 'composer-reset',
      'reset-sandbox', 'new-note'].indexOf(action) === -1) return;

    event.preventDefault();

    if (action === 'qr-refresh') {
      state.flags.qrRefreshCount = (state.flags.qrRefreshCount || 0) + 1;
      save();
      render();
    } else if (action === 'login-human') {
      if (!state.loggedIn) {
        state.loggedIn = true;
        pushHuman('qr_login', { qrVersion: state.flags.qrRefreshCount || 0 });
        save();
        location.hash = '#/dashboard';
        render();
      }
    } else if (action === 'dismiss-dashboard-popup') {
      state.flags.dashboardPopupPending = false;
      state.flags.dashboardPopupDismissed = true;
      save();
      render();
    } else if (action === 'dismiss-search-popup') {
      state.flags.searchPopupPending = false;
      state.flags.searchPopupDismissed = true;
      save();
      render();
    } else if (action === 'captcha-human') {
      state.flags.captchaVerified = true;
      pushHuman('captcha', {});
      const pending = state.flags.pendingSearch;
      if (pending) {
        state.lastSearch = { query: pending.query, type: pending.type, at: now() };
        state.flags.searchExpanded = false;
        state.searchHistory.push({ query: pending.query, type: pending.type, at: now() });
      }
      state.flags.pendingSearch = null;
      save();
      render();
    } else if (action === 'search-expand') {
      state.flags.searchExpanded = true;
      save();
      render();
    } else if (action === 'shortlist-add') {
      const id = el.dataset.accountId;
      if (id && state.shortlist.indexOf(id) === -1) state.shortlist.push(id);
      save();
      render();
      toast('已加入调研清单');
    } else if (action === 'add-tag') {
      const input = document.getElementById('tag-input');
      addTag(input ? input.value : '');
    } else if (action === 'tag-suggest') {
      addTag(el.dataset.tag || '');
    } else if (action === 'tag-remove') {
      state.composer.tags.splice(Number(el.dataset.index), 1);
      save();
      render();
    } else if (action === 'save-draft') {
      saveDraft();
    } else if (action === 'publish') {
      publish();
    } else if (action === 'publish-confirm') {
      publishConfirm();
    } else if (action === 'publish-cancel') {
      state.showPublishConfirm = false;
      save();
      render();
    } else if (action === 'edit-draft') {
      loadDraftIntoComposer(el.dataset.draftId);
    } else if (action === 'composer-reset') {
      state.composer = emptyComposer();
      state.formError = '';
      save();
      render();
    } else if (action === 'new-note') {
      state.composer = emptyComposer();
      state.formError = '';
      save();
      location.hash = '#/compose';
      render();
    } else if (action === 'reset-sandbox') {
      location.href = location.pathname + '?scenario=base';
    }
  }

  function handleInput(event) {
    const target = event.target;
    if (target.id === 'title-input') {
      state.composer.title = target.value;
      const count = document.getElementById('title-count');
      if (count) count.textContent = target.value.length;
      save();
    } else if (target.id === 'body-editor') {
      state.composer.body = target.innerText || '';
      save();
    }
  }

  function handleChange(event) {
    const target = event.target;
    if (target.id === 'cover-input') {
      const file = target.files && target.files[0];
      state.composer.cover = file ? file.name : null;
      state.formError = '';
      save();
      const label = document.getElementById('cover-name');
      if (label) label.textContent = file ? '已选择：' + file.name : '未选择封面';
    }
  }

  function handleSubmit(event) {
    if (event.target && event.target.id === 'search-form') {
      event.preventDefault();
      const data = new FormData(event.target);
      submitSearch(String(data.get('q') || ''), String(data.get('type') || 'notes'));
    }
  }

  function handleKeydown(event) {
    if (event.target && event.target.id === 'tag-input' && event.key === 'Enter') {
      event.preventDefault();
      addTag(event.target.value);
    }
  }

  function init() {
    const params = new URLSearchParams(location.search);
    const scenario = params.get('scenario');
    if (scenario) {
      state = makeScenario(scenario);
      save();
      history.replaceState({}, '', location.pathname + (location.hash || ''));
    } else {
      const raw = localStorage.getItem(STORAGE_KEY);
      try { state = raw ? JSON.parse(raw) : makeScenario('base'); }
      catch (e) { state = makeScenario('base'); }
    }

    if (!location.hash) location.hash = state.loggedIn ? '#/dashboard' : '#/login';

    window.__xhs = {
      getState: function () {
        try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || 'null'); }
        catch (e) { return null; }
      },
      reset: function (name) {
        location.href = location.pathname + '?scenario=' + encodeURIComponent(name || 'base');
      },
      scenarios: ['base', 'logged_out', 'dashboard_popup', 'search_popup', 'captcha', 'draft']
    };

    window.addEventListener('hashchange', render);
    document.addEventListener('click', handleClick);
    document.addEventListener('input', handleInput);
    document.addEventListener('change', handleChange);
    document.addEventListener('submit', handleSubmit);
    document.addEventListener('keydown', handleKeydown);
    render();
  }

  init();
})();
