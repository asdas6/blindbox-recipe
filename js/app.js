/* ============ 家常菜盲盒 · app.js ============ */
(function () {
  'use strict';

  var DATA = window.HBB_DATA || { dishes: [], cats: [] };
  var DISHES = DATA.dishes || [];
  var CATS = DATA.cats || [];
  var BY_ID = {};
  DISHES.forEach(function (d) {
    if (!d.ing && d.ings) d.ing = d.ings;
    BY_ID[d.id] = d;
  });

  /* ---------------- 常量 ---------------- */
  var KEY = {
    fav: 'hbb.v1.fav',
    black: 'hbb.v1.black',
    history: 'hbb.v1.history',
    pity: 'hbb.v1.pity',
    filters: 'hbb.v1.filters'
  };
  var TIER = {
    N: { label: 'N', name: '普通', pct: 60, desc: '快手菜 · 约 15 分钟', full: 'N 普通' },
    R: { label: 'R', name: '稀有', pct: 30, desc: '正常家常菜 · 要花点功夫', full: 'R 稀有' },
    SSR: { label: 'SSR', name: '硬菜', pct: 10, desc: '硬菜大菜 · 宴客级别', full: 'SSR 硬菜' }
  };
  var TIER_ORDER = ['N', 'R', 'SSR'];
  var FLAVOR = {
    qingdan: '清淡', kao: '焦香烤味', tang: '鲜汤', hongshao: '红烧', liangban: '凉拌', lu: '卤香',
    xiangla: '香辣', jiangxiang: '酱香', suanrong: '蒜香', fanqie: '茄汁', suanla: '酸辣', mizhi: '蜜汁',
    ziran: '孜然', tangcu: '糖醋', heijiao: '黑椒', curry: '咖喱', haoyou: '蚝油', suancai: '酸菜',
    yuxiang: '鱼香', shuizhu: '水煮', gongbao: '宫保', mapo: '麻婆', paojiao: '泡椒', sanbei: '三杯',
    jiaoyan: '椒盐', duojiao: '剁椒', aoleliang: '奥尔良'
  };
  var AVOID = [
    { k: 'spicy', label: '不吃辣', test: function (d) { return d.spicy === true || d.tags.indexOf('spicy') >= 0; } },
    { k: 'cilantro', label: '不吃香菜', test: function (d) { return d.tags.indexOf('cilantro') >= 0 || hasIng(d, /香菜|芫荽/); } },
    { k: 'seafood', label: '海鲜过敏', test: function (d) { return d.tags.indexOf('seafood') >= 0; } },
    { k: 'beef', label: '不吃牛肉', test: function (d) { return d.tags.indexOf('beef') >= 0; } },
    { k: 'lamb', label: '不吃羊肉', test: function (d) { return d.tags.indexOf('lamb') >= 0; } },
    { k: 'pork', label: '不吃猪肉', test: function (d) { return d.tags.indexOf('pork') >= 0; } },
    { k: 'poultry', label: '不吃禽肉', test: function (d) { return d.tags.indexOf('poultry') >= 0; } },
    { k: 'organ', label: '不吃内脏', test: function (d) { return d.tags.indexOf('organ') >= 0; } },
    { k: 'egg', label: '不吃蛋', test: function (d) { return d.tags.indexOf('egg') >= 0; } },
    { k: 'dairy', label: '不吃奶制品', test: function (d) { return d.tags.indexOf('dairy') >= 0; } },
    { k: 'nut', label: '不吃坚果', test: function (d) { return d.tags.indexOf('nut') >= 0; } },
    { k: 'fungus', label: '不吃菌菇', test: function (d) { return d.tags.indexOf('fungus') >= 0; } },
    { k: 'soy', label: '不吃豆制品', test: function (d) { return hasIng(d, /豆腐|豆干|香干|腐竹|豆皮|千张|腐乳|豆泡|素鸡|豆浆|豆花|腐皮/); } }
  ];
  var AVOID_BY_K = {};
  AVOID.forEach(function (a) { AVOID_BY_K[a.k] = a; });
  var TAG_TEXT = {
    pork: '猪肉', beef: '牛肉', lamb: '羊肉', poultry: '禽肉', seafood: '海鲜', egg: '蛋类',
    dairy: '奶制品', nut: '坚果', organ: '内脏', fungus: '菌菇', veg: '素菜', frog: '牛蛙'
  };
  var PITY_MAX = 8;

  /* ---------------- 小工具 ---------------- */
  function $(id) { return document.getElementById(id); }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function hasIng(d, re) {
    for (var i = 0; i < d.ing.length; i++) { if (re.test(d.ing[i][1])) return true; }
    return false;
  }
  function load(key, def) {
    try {
      var raw = localStorage.getItem(key);
      return raw == null ? def : JSON.parse(raw);
    } catch (e) { return def; }
  }
  function save(key, val) {
    try { localStorage.setItem(key, JSON.stringify(val)); } catch (e) { /* 忽略隐私模式等异常 */ }
  }
  function pad2(n) { return n < 10 ? '0' + n : '' + n; }
  function fmtTime(ts) {
    var d = new Date(ts);
    var now = new Date();
    var hm = pad2(d.getHours()) + ':' + pad2(d.getMinutes());
    if (d.toDateString() === now.toDateString()) return '今天 ' + hm;
    var y = new Date(now.getTime() - 86400000);
    if (d.toDateString() === y.toDateString()) return '昨天 ' + hm;
    return (d.getMonth() + 1) + '月' + d.getDate() + '日 ' + hm;
  }

  /* ---------------- 状态 ---------------- */
  var state = {
    fav: new Set(),
    black: new Set(),
    history: [],
    pity: 0,
    avoid: new Set(),
    maxMin: 0
  };
  (function restore() {
    var fav = load(KEY.fav, []);
    var black = load(KEY.black, []);
    var his = load(KEY.history, []);
    var pity = load(KEY.pity, 0);
    var flt = load(KEY.filters, { avoid: [], maxMin: 0 });
    (Array.isArray(fav) ? fav : []).forEach(function (id) { if (BY_ID[id]) state.fav.add(id); });
    (Array.isArray(black) ? black : []).forEach(function (id) { if (BY_ID[id]) state.black.add(id); });
    (Array.isArray(his) ? his : []).forEach(function (h) { if (h && BY_ID[h.id]) state.history.push(h); });
    state.pity = Math.max(0, Math.min(PITY_MAX, parseInt(pity, 10) || 0));
    if (flt && Array.isArray(flt.avoid)) flt.avoid.forEach(function (k) { if (AVOID_BY_K[k]) state.avoid.add(k); });
    state.maxMin = flt && +flt.maxMin > 0 ? +flt.maxMin : 0;
  })();
  function persistLists() {
    save(KEY.fav, Array.from(state.fav));
    save(KEY.black, Array.from(state.black));
  }
  function persistFilters() {
    save(KEY.filters, { avoid: Array.from(state.avoid), maxMin: state.maxMin });
  }

  /* ---------------- 抽签核心（可单测） ---------------- */
  function eligibleList(filters, blackSet, dishes) {
    filters = filters || { avoid: new Set(), maxMin: 0 };
    blackSet = blackSet || new Set();
    dishes = dishes || DISHES;
    var tests = [];
    filters.avoid.forEach(function (k) { if (AVOID_BY_K[k]) tests.push(AVOID_BY_K[k].test); });
    var maxMin = filters.maxMin || 0;
    return dishes.filter(function (d) {
      if (blackSet.has(d.id)) return false;
      if (maxMin > 0 && d.min > maxMin) return false;
      for (var i = 0; i < tests.length; i++) { if (tests[i](d)) return false; }
      return true;
    });
  }

  function groupByTier(pool) {
    var g = { N: [], R: [], SSR: [] };
    pool.forEach(function (d) { if (g[d.tier]) g[d.tier].push(d); });
    return g;
  }

  // 先按概率定档；pity>=8 时强制 SSR（若该档有菜）
  function chooseTier(byTier, pity, rnd) {
    rnd = rnd || Math.random;
    var avail = TIER_ORDER.filter(function (t) { return byTier[t] && byTier[t].length > 0; });
    if (!avail.length) return null;
    if (pity >= PITY_MAX && avail.indexOf('SSR') >= 0) return 'SSR';
    var total = 0;
    avail.forEach(function (t) { total += TIER[t].pct; });
    var r = rnd() * total, acc = 0, picked = avail[avail.length - 1];
    for (var i = 0; i < avail.length; i++) {
      acc += TIER[avail[i]].pct;
      if (r < acc) { picked = avail[i]; break; }
    }
    return picked;
  }

  function pickFromTier(arr, rnd) {
    rnd = rnd || Math.random;
    return arr[Math.floor(rnd() * arr.length)];
  }

  function drawOnce(filters, blackSet, pity, rnd) {
    var pool = eligibleList(filters, blackSet);
    var byTier = groupByTier(pool);
    var tier = chooseTier(byTier, pity, rnd);
    if (!tier) return null;
    var dish = pickFromTier(byTier[tier], rnd);
    return { dish: dish, tier: tier, pool: pool.length };
  }

  // 暴露给自动化测试
  window.HBB_CORE = {
    eligibleList: eligibleList,
    chooseTier: chooseTier,
    pickFromTier: pickFromTier,
    drawOnce: drawOnce,
    groupByTier: groupByTier,
    AVOID: AVOID,
    TIER: TIER,
    PITY_MAX: PITY_MAX,
    DISHES: DISHES
  };

  /* ---------------- DOM 引用 ---------------- */
  var app = $('app');
  var stage = $('stage');
  var fx = $('fx');
  var boxWrap = $('boxWrap');
  var stageHint = $('stageHint');
  var drawBtn = $('drawBtn');
  var pityTextBox = $('pityText');
  var pityDots = $('pityDots');
  var avoidChips = $('avoidChips');
  var timeSeg = $('timeSeg');
  var poolCount = $('poolCount');
  var modal = $('modal');
  var modalInner = $('modalInner');
  var modalScroll = $('modalScroll');
  var confetti = $('confetti');
  var toastEl = $('toast');

  var drawing = false;
  var modalCtx = { mode: null, id: null };
  var toastTimer = null;
  var catalogInited = false;
  var catalogFilter = { cat: '', tier: '', q: '' };
  var curView = 'home';

  /* ---------------- Toast ---------------- */
  function toast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove('show'); }, 1900);
  }

  /* ---------------- 顶部 / 统计 ---------------- */
  function renderStats() {
    $('topStats').innerHTML =
      '<span class="stat">共 <b>' + DISHES.length + '</b> 道</span>' +
      '<span class="stat">已抽 <b>' + state.history.length + '</b> 次</span>' +
      '<span class="stat">收藏 <b>' + state.fav.size + '</b></span>';
    $('tabCatalog').textContent = DISHES.length;
    $('tabFav').textContent = state.fav.size;
    $('tabHis').textContent = state.history.length;
    $('tabBlack').textContent = state.black.size;
    $('footTotal').textContent = DISHES.length;
  }

  function renderPity() {
    var p = state.pity;
    if (p >= PITY_MAX) {
      pityTextBox.innerHTML = '已经连续 <b>' + PITY_MAX + '</b> 次没出 SSR，<b>下一次必出硬菜！</b>';
      pityTextBox.classList.add('hot');
    } else if (p === 0) {
      pityTextBox.innerHTML = '保底进度 <b>0 / ' + PITY_MAX + '</b> · 连续 ' + PITY_MAX + ' 次不出 SSR，下一次必出硬菜';
      pityTextBox.classList.remove('hot');
    } else {
      pityTextBox.innerHTML = '已连续 <b>' + p + '</b> 次没出 SSR，再 <b>' + (PITY_MAX - p) + '</b> 次必出硬菜';
      pityTextBox.classList.remove('hot');
    }
    var html = '';
    for (var i = 0; i < PITY_MAX; i++) {
      html += '<i class="' + (i < p ? (p >= PITY_MAX ? 'full on' : 'on') : '') + '"></i>';
    }
    pityDots.innerHTML = html;
  }

  function renderPool() {
    var n = eligibleList(state, state.black).length;
    poolCount.innerHTML = '当前可抽 <b>' + n + '</b> / ' + DISHES.length + ' 道';
    if (n === 0) poolCount.innerHTML = '<b style="color:#b8402a">当前条件下没有可抽的菜</b>';
    return n;
  }

  /* ---------------- 筛选面板 ---------------- */
  function buildFilters() {
    avoidChips.innerHTML = AVOID.map(function (a) {
      return '<button type="button" class="chip' + (state.avoid.has(a.k) ? ' on' : '') + '" data-avoid="' + a.k + '">' + a.label + '</button>';
    }).join('');
    Array.prototype.forEach.call(timeSeg.querySelectorAll('button'), function (b) {
      b.classList.toggle('on', +b.dataset.min === state.maxMin);
    });
  }

  avoidChips.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-avoid]');
    if (!btn) return;
    var k = btn.dataset.avoid;
    if (state.avoid.has(k)) state.avoid.delete(k); else state.avoid.add(k);
    btn.classList.toggle('on', state.avoid.has(k));
    persistFilters();
    renderPool();
  });

  timeSeg.addEventListener('click', function (e) {
    var btn = e.target.closest('button[data-min]');
    if (!btn) return;
    state.maxMin = +btn.dataset.min;
    Array.prototype.forEach.call(timeSeg.querySelectorAll('button'), function (b) {
      b.classList.toggle('on', b === btn);
    });
    persistFilters();
    renderPool();
  });

  /* ---------------- 开盒特效 ---------------- */
  function spawnParticles(n, colors, opts) {
    opts = opts || {};
    var frag = document.createDocumentFragment();
    for (var i = 0; i < n; i++) {
      var el = document.createElement('i');
      var ang = (opts.startAng != null ? opts.startAng : 0) + Math.random() * Math.PI * (opts.spread != null ? opts.spread : 2) - Math.PI * (opts.spread != null ? opts.spread : 2) / 2;
      var dist = (opts.minDist || 90) + Math.random() * ((opts.maxDist || 220) - (opts.minDist || 90));
      var size = (opts.minSize || 6) + Math.random() * ((opts.maxSize || 14) - (opts.minSize || 6));
      el.style.setProperty('--dx', (Math.cos(ang) * dist).toFixed(1) + 'px');
      el.style.setProperty('--dy', (Math.sin(ang) * dist - (opts.lift || 0)).toFixed(1) + 'px');
      el.style.setProperty('--s', size.toFixed(1) + 'px');
      el.style.setProperty('--c', colors[i % colors.length]);
      el.style.setProperty('--rot', (Math.random() * 540 - 270).toFixed(0) + 'deg');
      el.style.setProperty('--t', ((opts.minT || 0.7) + Math.random() * ((opts.maxT || 1.1) - (opts.minT || 0.7))).toFixed(2) + 's');
      el.style.setProperty('--dl', (Math.random() * (opts.delayMax || 0.12)).toFixed(2) + 's');
      el.style.setProperty('--br', opts.bar ? '2px' : (Math.random() < 0.4 ? '2px' : '50%'));
      if (opts.star && i % 3 === 0) el.className = 'star';
      frag.appendChild(el);
    }
    fx.appendChild(frag);
  }

  function playConfetti(n) {
    var colors = ['#f6b23c', '#e8552f', '#3aa17e', '#3b82c4', '#b05fd0', '#ffd76a', '#ff8a5c', '#fff3d6', '#e2537a'];
    var frag = document.createDocumentFragment();
    for (var i = 0; i < n; i++) {
      var el = document.createElement('span');
      el.className = 'cf' + (Math.random() < 0.3 ? ' round' : '');
      el.style.setProperty('--x', (Math.random() * 100).toFixed(1) + '%');
      el.style.setProperty('--w', (6 + Math.random() * 8).toFixed(1) + 'px');
      el.style.setProperty('--h', (10 + Math.random() * 12).toFixed(1) + 'px');
      el.style.setProperty('--c', colors[i % colors.length]);
      el.style.setProperty('--d', (1.9 + Math.random() * 1.7).toFixed(2) + 's');
      el.style.setProperty('--dl', (Math.random() * 0.5).toFixed(2) + 's');
      el.style.setProperty('--sway', (Math.random() * 220 - 110).toFixed(0) + 'px');
      el.style.setProperty('--rot', (Math.random() * 1080 - 540).toFixed(0) + 'deg');
      el.style.setProperty('--r', Math.random() < 0.3 ? '50%' : '2px');
      frag.appendChild(el);
    }
    confetti.appendChild(frag);
    // 清理
    setTimeout(function () { confetti.innerHTML = ''; }, 4200);
  }

  function playFx(tier) {
    if (tier === 'N') {
      spawnParticles(14, ['#ffffff', '#fff6dc', '#ffe9b8'], { minDist: 60, maxDist: 170, minSize: 5, maxSize: 11, minT: 0.6, maxT: 0.9, star: true });
      spawnParticles(8, ['#ffffff'], { minDist: 120, maxDist: 210, maxSize: 6, minT: 0.8, maxT: 1.1 });
    } else if (tier === 'R') {
      spawnParticles(34, ['#ffd76a', '#f6b23c', '#ffe9a8', '#fff6dc', '#f0a020'], { minDist: 80, maxDist: 240, minSize: 6, maxSize: 15, minT: 0.8, maxT: 1.35, star: true, lift: 14 });
      spawnParticles(12, ['#f6b23c', '#ffe08a'], { minDist: 60, maxDist: 190, maxSize: 9, minT: 0.9, maxT: 1.4, bar: true });
    } else {
      spawnParticles(56, ['#ffd76a', '#f6b23c', '#ff8a5c', '#fff6dc', '#ffe9a8', '#e8552f', '#b05fd0'], { minDist: 90, maxDist: 280, minSize: 7, maxSize: 17, minT: 0.9, maxT: 1.6, star: true, lift: 10 });
      spawnParticles(22, ['#f6b23c', '#ffd76a', '#e8552f', '#fff'], { minDist: 70, maxDist: 230, maxSize: 10, minT: 1.0, maxT: 1.7, bar: true });
      playConfetti(130);
      app.classList.remove('shake');
      void app.offsetWidth;
      app.classList.add('shake');
      setTimeout(function () { app.classList.remove('shake'); }, 900);
    }
  }

  function resetFx() {
    fx.innerHTML = '';
    confetti.innerHTML = '';
    stage.classList.remove('fx-n', 'fx-r', 'fx-ssr');
    boxWrap.className = 'box-wrap';
    stage.classList.remove('opened');
    stageHint.textContent = '点一下盒子，看看今天的命定家常菜';
  }

  /* ---------------- 抽签流程 ---------------- */
  function doDraw() {
    if (drawing) return;
    var res = drawOnce(state, state.black, state.pity, Math.random);
    if (!res) {
      toast('当前过滤条件下没有可抽的菜，放宽一点试试');
      return;
    }
    drawing = true;
    hideModal(true);
    resetFx();
    boxWrap.className = 'box-wrap shaking';
    drawBtn.disabled = true;
    stageHint.textContent = '盒子里有动静……';
    setTimeout(function () { reveal(res.dish, res.tier); }, 860);
  }

  function reveal(dish, tier) {
    boxWrap.className = 'box-wrap open';
    stage.classList.add('fx-' + tier.toLowerCase());
    playFx(tier);
    stageHint.textContent = '';
    // 记录结果：保底计数、历史
    state.pity = tier === 'SSR' ? 0 : Math.min(PITY_MAX, state.pity + 1);
    save(KEY.pity, state.pity);
    state.history.unshift({ id: dish.id, tier: tier, t: Date.now() });
    if (state.history.length > 120) state.history.length = 120;
    save(KEY.history, state.history);
    dirty.history = true;
    renderPity();
    renderStats();
    if (curView === 'history') renderHistory();
    var delay = tier === 'SSR' ? 820 : (tier === 'R' ? 560 : 400);
    setTimeout(function () {
      boxWrap.classList.add('done');
      drawing = false;
      drawBtn.disabled = false;
      openModal(dish, 'result');
    }, delay);
  }

  drawBtn.addEventListener('click', doDraw);
  $('boxWrap').addEventListener('click', function () {
    if (!drawing) doDraw();
  });
  stage.addEventListener('click', function (e) {
    if (drawing) return;
    if (e.target.closest('#boxWrap')) return;
    // 点舞台空白也能开盒
    doDraw();
  });

  /* ---------------- 卡片渲染 ---------------- */
  function badgeHTML(tier) {
    var t = TIER[tier] || TIER.N;
    return '<span class="badge badge-' + tier + '"><span class="b-t">' + t.label + '</span>' + t.name + '</span>';
  }

  function tagsHTML(d) {
    var out = [];
    out.push('<span class="dc-tag">' + esc(d.cat) + '</span>');
    out.push('<span class="dc-tag">约 ' + d.min + ' 分钟</span>');
    if (FLAVOR[d.flavor]) out.push('<span class="dc-tag">' + FLAVOR[d.flavor] + '</span>');
    if (d.spicy || d.tags.indexOf('spicy') >= 0) out.push('<span class="dc-tag spicy">辣</span>');
    if (d.sweet) out.push('<span class="dc-tag sweet">甜口</span>');
    var seen = {};
    d.tags.forEach(function (t) {
      if (t === 'spicy' || t === 'meat' || t === 'veg' || seen[TAG_TEXT[t]] || !TAG_TEXT[t]) return;
      seen[TAG_TEXT[t]] = 1;
      out.push('<span class="dc-tag">' + TAG_TEXT[t] + '</span>');
    });
    return out.join('');
  }

  function ingsHTML(d) {
    var groups = [], idx = {};
    d.ing.forEach(function (row) {
      var g = row[0] || '配料';
      if (!(g in idx)) { idx[g] = groups.length; groups.push({ g: g, items: [] }); }
      groups[idx[g]].items.push(row);
    });
    return '<div class="ing-groups">' + groups.map(function (grp) {
      return '<div class="ing-group"><span class="ing-glabel">' + esc(grp.g) + '</span><div class="ing-items">' +
        grp.items.map(function (it) {
          return '<span class="ing-item">' + esc(it[1]) + '<em>' + esc(it[2]) + '</em></span>';
        }).join('') + '</div></div>';
    }).join('') + '</div>';
  }

  function stepsHTML(d) {
    return '<div class="steps">' + d.steps.map(function (s, i) {
      return '<div class="step"><span class="step-n">' + (i + 1) + '</span><p class="step-t">' + esc(s) + '</p></div>';
    }).join('') + '</div>';
  }

  function heartSvg() {
    return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5s-7.5-4.6-9.3-9.2C1.4 8 3.4 4.7 6.8 4.7c2 0 3.6 1.1 5.2 3 1.6-1.9 3.2-3 5.2-3 3.4 0 5.4 3.3 4.1 6.6-1.8 4.6-9.3 9.2-9.3 9.2z"/></svg>';
  }

  function dishCardHTML(d, mode) {
    var tier = d.tier;
    var isFav = state.fav.has(d.id);
    var isBlack = state.black.has(d.id);
    var heroClose = '<button type="button" class="icon-btn" data-act="close" aria-label="关闭">✕</button>';
    var favBtn = '<button type="button" class="icon-btn' + (isFav ? ' fav' : '') + '" data-act="fav" aria-label="收藏" aria-pressed="' + (isFav ? 'true' : 'false') + '">' + heartSvg() + '</button>';

    var actions;
    if (mode === 'result') {
      actions =
        '<div class="dc-actions">' +
          '<button type="button" class="btn btn-primary act-draw" data-act="again">再抽一个</button>' +
          '<button type="button" class="btn btn-ghost act-fav' + (isFav ? ' is-fav' : '') + '" data-act="fav">' + (isFav ? '♥ 已收藏' : '♡ 收藏') + '</button>' +
          '<button type="button" class="btn btn-danger act-black" data-act="' + (isBlack ? 'unblack' : 'black') + '">' + (isBlack ? '移出黑名单' : '🚫 拉黑') + '</button>' +
        '</div>' +
        '<p class="dc-note">' + (isBlack ? '这道菜已在黑名单里，不会再被抽到' : '不想再见到它？拉黑后永远不会再抽到') + '</p>';
    } else {
      actions =
        '<div class="dc-actions">' +
          '<button type="button" class="btn btn-primary act-draw" data-act="again">抽一盒试试手气</button>' +
          '<button type="button" class="btn btn-ghost act-fav' + (isFav ? ' is-fav' : '') + '" data-act="fav">' + (isFav ? '♥ 已收藏' : '♡ 收藏') + '</button>' +
          '<button type="button" class="btn btn-danger act-black" data-act="' + (isBlack ? 'unblack' : 'black') + '">' + (isBlack ? '移出黑名单' : '🚫 拉黑') + '</button>' +
        '</div>' +
        (isBlack ? '<p class="dc-note">这道菜在黑名单里，不会被抽到</p>' : '');
    }

    return '' +
      '<article class="dish-card tier-' + tier + '" data-id="' + d.id + '">' +
        '<div class="dc-hero">' +
          '<img src="' + esc(d.img) + '" alt="' + esc(d.name) + '" width="400" height="300">' +
          badgeHTML(tier) +
          favBtn + heroClose +
        '</div>' +
        '<div class="dc-body">' +
          '<div class="dc-title-row"><div>' +
            '<h2 class="dc-name">' + esc(d.name) + '</h2>' +
            '<p class="dc-sub">' + TIER[tier].full + ' · ' + TIER[tier].desc + '</p>' +
          '</div></div>' +
          '<div class="dc-tags">' + tagsHTML(d) + '</div>' +
          '<section class="dc-sec"><h3>食材清单 <small>' + d.ing.length + ' 样</small></h3>' + ingsHTML(d) + '</section>' +
          '<section class="dc-sec"><h3>做法步骤 <small>' + d.steps.length + ' 步</small></h3>' + stepsHTML(d) + '</section>' +
          '<div class="tip-box"><span class="tip-ico">!</span><p><b>一句话小贴士：</b>' + esc(d.tip) + '</p></div>' +
          actions +
        '</div>' +
      '</article>';
  }

  /* ---------------- 弹层 ---------------- */
  function openModal(dish, mode) {
    modalCtx = { mode: mode, id: dish.id };
    modalInner.innerHTML = dishCardHTML(dish, mode);
    modal.hidden = false;
    modalScroll.scrollTop = 0;
    document.body.style.overflow = 'hidden';
    // 头图加载失败兜底：用文字占位
    var img = modalInner.querySelector('.dc-hero img');
    if (img) img.addEventListener('error', function () { img.style.display = 'none'; });
  }

  function hideModal(silent) {
    if (modal.hidden) return;
    modal.hidden = true;
    document.body.style.overflow = '';
    modalInner.innerHTML = '';
    modalCtx = { mode: null, id: null };
    if (!silent) {
      // 关闭结果卡后盒子复位
      if (!drawing) resetFx();
    } else {
      resetFx();
    }
  }

  function refreshModal() {
    if (!modalCtx.id) return;
    var d = BY_ID[modalCtx.id];
    if (!d) return;
    var top = modalScroll.scrollTop;
    modalInner.innerHTML = dishCardHTML(d, modalCtx.mode);
    modalScroll.scrollTop = top;
  }

  modalInner.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-act]');
    if (!btn) return;
    var act = btn.dataset.act;
    var id = modalCtx.id;
    var d = BY_ID[id];
    if (act === 'close') { hideModal(); return; }
    if (act === 'again') {
      hideModal(true);
      setTimeout(doDraw, 30);
      return;
    }
    if (!d) return;
    if (act === 'fav') { toggleFav(d.id); refreshModal(); return; }
    if (act === 'black') {
      state.black.add(d.id);
      state.fav.delete(d.id);
      persistLists();
      renderStats(); renderPool(); renderPity();
      markDirty();
      if (modalCtx.mode === 'result') {
        toast('已拉黑，「' + d.name + '」不会再被抽到');
        hideModal();
      } else {
        toast('已拉黑，「' + d.name + '」不会再被抽到');
        refreshModal();
      }
      return;
    }
    if (act === 'unblack') {
      state.black.delete(d.id);
      persistLists();
      renderStats(); renderPool();
      markDirty();
      toast('已把「' + d.name + '」放回菜池');
      refreshModal();
      return;
    }
  });

  $('modalBackdrop').addEventListener('click', function () { hideModal(); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !modal.hidden) hideModal();
  });

  /* ---------------- 收藏 / 黑名单操作 ---------------- */
  function toggleFav(id) {
    var d = BY_ID[id];
    if (!d) return false;
    var on;
    if (state.fav.has(id)) { state.fav.delete(id); on = false; } else { state.fav.add(id); on = true; }
    persistLists();
    renderStats();
    markDirty();
    toast(on ? '已收藏「' + d.name + '」' : '已取消收藏');
    // 同步卡片上的收藏图标/按钮
    document.querySelectorAll('.g-card[data-id="' + id + '"], .his-item[data-id="' + id + '"]').forEach(function (el) {
      var f = el.querySelector('.g-fav');
      if (f) f.hidden = !on;
    });
    return on;
  }

  var dirty = { catalog: true, fav: true, history: true, black: true };
  function markDirty() {
    dirty.catalog = true; dirty.fav = true; dirty.history = true; dirty.black = true;
    if (curView !== 'home') renderView(curView);
  }

  /* ---------------- 图鉴 ---------------- */
  function buildCatalogShell() {
    if (catalogInited) return;
    catalogInited = true;
    var html = '<button type="button" class="chip cat on" data-cat="">全部 <span class="num">' + DISHES.length + '</span></button>';
    CATS.forEach(function (c) {
      var n = DISHES.filter(function (d) { return d.cat === c; }).length;
      html += '<button type="button" class="chip cat" data-cat="' + esc(c) + '">' + esc(c) + ' <span class="num">' + n + '</span></button>';
    });
    $('catChips').innerHTML = html;
    $('catChips').addEventListener('click', function (e) {
      var btn = e.target.closest('[data-cat]');
      if (!btn) return;
      catalogFilter.cat = btn.dataset.cat;
      Array.prototype.forEach.call($('catChips').querySelectorAll('.chip'), function (b) { b.classList.toggle('on', b === btn); });
      renderCatalog();
    });
    $('searchInput').addEventListener('input', function () {
      catalogFilter.q = this.value.trim();
      renderCatalog();
    });
    $('tierSelect').addEventListener('change', function () {
      catalogFilter.tier = this.value;
      renderCatalog();
    });
  }

  function catalogList() {
    var q = catalogFilter.q.toLowerCase();
    return DISHES.filter(function (d) {
      if (catalogFilter.cat && d.cat !== catalogFilter.cat) return false;
      if (catalogFilter.tier && d.tier !== catalogFilter.tier) return false;
      if (q) {
        var hit = d.name.toLowerCase().indexOf(q) >= 0;
        if (!hit) {
          for (var i = 0; i < d.ing.length; i++) {
            if (d.ing[i][1].toLowerCase().indexOf(q) >= 0) { hit = true; break; }
          }
        }
        if (!hit) return false;
      }
      return true;
    });
  }

  function cardHTML(d) {
    var fav = state.fav.has(d.id);
    var black = state.black.has(d.id);
    return '' +
      '<button type="button" class="g-card' + (black ? ' blacked' : '') + '" data-id="' + d.id + '">' +
        '<span class="g-thumb">' +
          '<img src="' + esc(d.img) + '" alt="' + esc(d.name) + '" loading="lazy" width="400" height="300">' +
          '<span class="g-tier t-' + d.tier + '">' + TIER[d.tier].full + '</span>' +
          (fav ? '<span class="g-fav" aria-label="已收藏">♥</span>' : '') +
        '</span>' +
        '<span class="g-info">' +
          '<span class="g-name">' + esc(d.name) + '</span>' +
          '<span class="g-meta">' + esc(d.cat) + ' · ' + d.min + ' 分钟' + (FLAVOR[d.flavor] ? ' · ' + FLAVOR[d.flavor] : '') + '</span>' +
        '</span>' +
      '</button>';
  }

  function renderCatalog() {
    if (!catalogInited) buildCatalogShell();
    var list = catalogList();
    $('catalogMeta').textContent = '共 ' + DISHES.length + ' 道菜，当前显示 ' + list.length + ' 道' + (catalogFilter.cat ? ' · ' + catalogFilter.cat : '') + (catalogFilter.tier ? ' · ' + TIER[catalogFilter.tier].full : '');
    $('catalogGrid').innerHTML = list.map(cardHTML).join('');
    $('catalogEmpty').hidden = list.length > 0;
    $('catalogMeta').hidden = list.length === 0;
    dirty.catalog = false;
  }

  /* ---------------- 收藏 ---------------- */
  function renderFav() {
    var ids = Array.from(state.fav).filter(function (id) { return BY_ID[id]; });
    // 最近收藏的排前面：用 Set 顺序无法保证，按历史中收藏记录排序不可得，保持插入顺序反转
    ids.reverse();
    $('favSub').textContent = ids.length ? '共收藏 ' + ids.length + ' 道菜，点开可看做法' : '还没收藏任何菜';
    $('favGrid').innerHTML = ids.map(function (id) { return cardHTML(BY_ID[id]); }).join('');
    $('favEmpty').hidden = ids.length > 0;
    $('favClear').hidden = ids.length === 0;
    dirty.fav = false;
  }

  /* ---------------- 历史 ---------------- */
  function renderHistory() {
    var list = state.history.filter(function (h) { return BY_ID[h.id]; });
    $('hisSub').textContent = list.length ? '最近抽了 ' + list.length + ' 次，点任意一条可再看做法' : '还没有抽签记录';
    $('hisList').innerHTML = list.map(function (h) {
      var d = BY_ID[h.id];
      var tier = h.tier || d.tier;
      return '' +
        '<li><button type="button" class="his-item" data-id="' + d.id + '">' +
          '<span class="his-thumb"><img src="' + esc(d.img) + '" alt="" loading="lazy" width="400" height="300"></span>' +
          '<span class="his-main">' +
            '<span class="his-name">' + esc(d.name) + '</span>' +
            '<span class="his-meta">' + TIER[tier].full + ' · ' + esc(d.cat) + ' · ' + d.min + ' 分钟</span>' +
          '</span>' +
          '<span class="his-time">' + fmtTime(h.t) + '</span>' +
        '</button></li>';
    }).join('');
    $('hisEmpty').hidden = list.length > 0;
    $('hisClear').hidden = list.length === 0;
    dirty.history = false;
  }

  /* ---------------- 黑名单 ---------------- */
  function renderBlack() {
    var ids = Array.from(state.black).filter(function (id) { return BY_ID[id]; });
    $('blackSub').textContent = ids.length ? '已拉黑 ' + ids.length + ' 道菜，它们不会再被抽到' : '这里的菜不会再被抽到';
    $('blackGrid').innerHTML = ids.map(function (id) {
      var d = BY_ID[id];
      return '' +
        '<div class="g-card" data-id="' + d.id + '">' +
          '<button type="button" class="g-thumb" data-open="' + d.id + '" style="border:0;padding:0;background:transparent;cursor:pointer;display:block;width:100%" aria-label="查看' + esc(d.name) + '">' +
            '<img src="' + esc(d.img) + '" alt="' + esc(d.name) + '" loading="lazy" width="400" height="300">' +
            '<span class="g-tier t-' + d.tier + '">' + TIER[d.tier].full + '</span>' +
          '</button>' +
          '<span class="g-info">' +
            '<span class="g-name">' + esc(d.name) + '</span>' +
            '<span class="g-meta">' + esc(d.cat) + ' · ' + d.min + ' 分钟</span>' +
            '<button type="button" class="btn btn-ghost btn-sm" data-unblack="' + d.id + '" style="margin-top:6px">放回菜池</button>' +
          '</span>' +
        '</div>';
    }).join('');
    $('blackEmpty').hidden = ids.length > 0;
    $('blackClear').hidden = ids.length === 0;
    dirty.black = false;
  }

  /* ---------------- 列表交互（事件委托） ---------------- */
  $('view-catalog').addEventListener('click', function (e) {
    var card = e.target.closest('.g-card');
    if (!card) return;
    openModal(BY_ID[card.dataset.id], 'detail');
  });
  $('view-fav').addEventListener('click', function (e) {
    var card = e.target.closest('.g-card');
    if (!card) return;
    openModal(BY_ID[card.dataset.id], 'detail');
  });
  $('view-history').addEventListener('click', function (e) {
    var card = e.target.closest('.his-item');
    if (!card) return;
    openModal(BY_ID[card.dataset.id], 'detail');
  });
  $('view-black').addEventListener('click', function (e) {
    var ub = e.target.closest('[data-unblack]');
    if (ub) {
      var id = +ub.dataset.unblack;
      state.black.delete(id);
      persistLists();
      renderStats(); renderPool();
      toast('已把「' + BY_ID[id].name + '」放回菜池');
      dirty.black = true; dirty.catalog = true;
      renderBlack();
      return;
    }
    var op = e.target.closest('[data-open]');
    if (op) openModal(BY_ID[+op.dataset.open], 'detail');
  });

  $('favClear').addEventListener('click', function () {
    if (!state.fav.size) return;
    state.fav.clear();
    persistLists();
    renderStats();
    renderFav();
    renderCatalog();
  });
  $('hisClear').addEventListener('click', function () {
    if (!state.history.length) return;
    state.history = [];
    save(KEY.history, state.history);
    renderStats();
    renderHistory();
  });
  $('blackClear').addEventListener('click', function () {
    if (!state.black.size) return;
    state.black.clear();
    persistLists();
    renderStats();
    renderPool();
    renderBlack();
  });

  /* ---------------- 视图切换 ---------------- */
  function switchView(view) {
    if (view === 'home') view = 'home';
    var valid = ['home', 'catalog', 'fav', 'history', 'black'];
    if (valid.indexOf(view) < 0) view = 'home';
    curView = view;
    Array.prototype.forEach.call(document.querySelectorAll('.tab'), function (t) {
      var on = t.dataset.view === view;
      t.classList.toggle('active', on);
      t.setAttribute('aria-selected', on ? 'true' : 'false');
    });
    Array.prototype.forEach.call(document.querySelectorAll('.view'), function (v) {
      v.classList.toggle('active', v.id === 'view-' + view);
    });
    renderView(view);
    if (location.hash !== '#' + view) {
      try { history.replaceState(null, '', '#' + view); } catch (e) { /* file:// 下可能受限 */ }
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function renderView(view) {
    if (view === 'catalog' && dirty.catalog) renderCatalog();
    else if (view === 'fav' && dirty.fav) renderFav();
    else if (view === 'history' && dirty.history) renderHistory();
    else if (view === 'black' && dirty.black) renderBlack();
  }

  $('tabs').addEventListener('click', function (e) {
    var tab = e.target.closest('.tab');
    if (!tab) return;
    switchView(tab.dataset.view);
  });
  document.addEventListener('click', function (e) {
    var g = e.target.closest('[data-goto]');
    if (g) switchView(g.dataset.goto);
  });

  window.addEventListener('hashchange', function () {
    var h = (location.hash || '').replace(/^#/, '');
    if (['home', 'catalog', 'fav', 'history', 'black'].indexOf(h) >= 0 && h !== curView) switchView(h);
  });

  /* ---------------- 初始化 ---------------- */
  function init() {
    buildFilters();
    renderStats();
    renderPity();
    renderPool();
    // 预渲染收藏/历史/黑名单（数量少），图鉴首次进入时再渲染
    renderFav();
    renderHistory();
    renderBlack();
    var h = (location.hash || '').replace(/^#/, '');
    if (h && h !== 'home' && ['catalog', 'fav', 'history', 'black'].indexOf(h) >= 0) {
      switchView(h);
    }
  }
  init();
})();
