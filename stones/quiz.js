// 石の図鑑「博士クイズ」とバッジ（tools/stones/build.py が各ページに quiz を出す）
// バッジはこの端末の localStorage（ishimon-zukan-badges）に保存する。ゲーム（/game/）も同じキーを読んで称号を出す。
(function () {
  var KEY = 'ishimon-zukan-badges';
  var LEVELS = [
    { n: 25, name: '大博士', icon: '👑' },
    { n: 10, name: '石博士', icon: '🎓' },
    { n: 3, name: '石博士 見習い', icon: '🔰' }
  ];
  function load() {
    try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { return {}; }
  }
  function save(b) {
    try { localStorage.setItem(KEY, JSON.stringify(b)); } catch (e) {}
  }
  function count(b) { return Object.keys(b).length; }
  function level(n) {
    for (var i = 0; i < LEVELS.length; i++) if (n >= LEVELS[i].n) return LEVELS[i];
    return null;
  }
  function nextLevel(n) {
    for (var i = LEVELS.length - 1; i >= 0; i--) if (n < LEVELS[i].n) return LEVELS[i];
    return null;
  }
  function levelLine(n) {
    var lv = level(n), nx = nextLevel(n);
    var s = lv ? lv.icon + ' いまの称号：<strong>' + lv.name + '</strong>' : 'バッジを3こ集めると「石博士 見習い」になれるよ';
    if (nx && lv) s += '<br>あと <strong>' + (nx.n - n) + 'こ</strong> で「' + nx.name + '」';
    return s;
  }
  function gtagEv(name, params) { try { if (window.gtag) window.gtag('event', name, params || {}); } catch (e) {} }

  // ===== 石のページ：クイズ =====
  var quiz = document.getElementById('quiz');
  if (quiz) {
    var sid = quiz.getAttribute('data-sid'), name = quiz.getAttribute('data-name');
    var qs = quiz.querySelectorAll('.qz-q');
    var result = quiz.querySelector('.qz-result');
    var answered = 0, correct = 0;
    var already = !!load()[sid];
    if (already) {
      var lead = quiz.querySelector('.qz-lead');
      if (lead) lead.innerHTML = '🎖️ <strong>' + name + 'バッジ</strong>は、もう持っているよ！ もう一度ためしてもOK。';
    }
    function finish() {
      result.hidden = false;
      if (correct === qs.length) {
        var b = load(), isNew = !b[sid];
        if (isNew) { b[sid] = Date.now(); save(b); }
        var n = count(b);
        result.className = 'qz-result qz-win';
        result.innerHTML = '<div class="qz-badge" aria-hidden="true">🎖️</div>' +
          '<div class="qz-win-t">ぜんぶ正解！ ' + (isNew ? '「' + name + 'バッジ」をゲット！' : 'さすが博士！') + '</div>' +
          '<div class="qz-win-n">あつめたバッジ：<strong>' + n + 'こ</strong></div>' +
          '<div class="qz-win-l">' + levelLine(n) + '</div>' +
          (level(n) ? '<div class="qz-win-g">ゲームでも同じ称号がもらえるよ（<a href="/game/">ゲームを開く</a>）</div>' : '') +
          '<div class="qz-win-a"><a href="/stones/#badge-summary">スタンプ帳を見る・ほかの石もちょうせん →</a></div>';
        if (isNew) gtagEv('zukan_badge', { stone: sid, total: n });
      } else {
        result.className = 'qz-result qz-lose';
        result.innerHTML = '<div class="qz-win-t">' + qs.length + '問中 ' + correct + '問 正解！</div>' +
          '<div>ページを読み返して、もう一度ちょうせんしよう。</div>' +
          '<button type="button" class="qz-retry">もう一度ちょうせん</button>';
        result.querySelector('.qz-retry').addEventListener('click', reset);
      }
      result.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
    function reset() {
      answered = 0; correct = 0; result.hidden = true;
      qs.forEach(function (q) {
        q.removeAttribute('data-done');
        q.querySelectorAll('.qz-c').forEach(function (c) { c.disabled = false; c.classList.remove('ok', 'ng', 'show'); });
        q.querySelector('.qz-x').hidden = true;
      });
      quiz.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
    qs.forEach(function (q) {
      q.querySelectorAll('.qz-c').forEach(function (c) {
        c.addEventListener('click', function () {
          if (q.getAttribute('data-done')) return;
          q.setAttribute('data-done', '1');
          var ok = c.getAttribute('data-ok') === '1';
          c.classList.add(ok ? 'ok' : 'ng');
          q.querySelectorAll('.qz-c').forEach(function (o) {
            o.disabled = true;
            if (o.getAttribute('data-ok') === '1') o.classList.add('show');
          });
          var x = q.querySelector('.qz-x');
          if (!x.getAttribute('data-base')) x.setAttribute('data-base', x.textContent);
          x.textContent = (ok ? '⭕ せいかい！ ' : '❌ ざんねん。 ') + x.getAttribute('data-base');
          x.className = 'qz-x ' + (ok ? 'is-ok' : 'is-ng');
          x.hidden = false;
          answered++; if (ok) correct++;
          if (answered === qs.length) setTimeout(finish, 400);
        });
      });
    });
  }

  // ===== 一覧ページ：スタンプ帳（集めた数・まだの数）と、持っている石のしるし =====
  var sum = document.getElementById('badge-summary');
  if (sum) {
    var b = load(), slots = sum.querySelectorAll('.st-slot'), total = slots.length, n = 0;
    slots.forEach(function (s) {
      if (b[s.getAttribute('data-sid')]) { s.classList.add('got'); n++; }
    });
    var rest = total - n, head = sum.querySelector('.bs-head');
    var t = n === total
      ? '<div class="bs-t">🏆 コンプリート！ <strong>' + n + '</strong> / ' + total + 'こ</div>'
      : '<div class="bs-t">🎖️ 博士バッジ スタンプ帳 <strong>' + n + '</strong> / ' + total + 'こ</div>';
    var s2 = n === 0
      ? '石のページの「博士クイズ」に3問ぜんぶ正解すると、スタンプがおせるよ。'
      : n === total ? 'ぜんぶの石のバッジを集めたよ！ 新しい石がふえたら、またちょうせんしてね。'
      : 'あと <strong>' + rest + 'こ</strong> でコンプリート！';
    head.innerHTML = t + '<div class="bs-bar"><span style="width:' + Math.round(n / total * 100) + '%"></span></div>' +
      '<div class="bs-s">' + s2 + (n > 0 ? '<br>' + levelLine(n) : '') + '</div>';
    if (n === total) sum.classList.add('complete');
    document.querySelectorAll('.stone-card').forEach(function (c) {
      var m = (c.getAttribute('href') || '').match(/\/stones\/([\w-]+)\.html/);
      if (m && b[m[1]]) c.classList.add('has-badge');
    });
  }
})();
