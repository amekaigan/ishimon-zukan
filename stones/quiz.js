// 石の図鑑「博士クイズ」とバッジ（tools/stones/build.py が各ページに quiz を出す）
// 2026-12-22〜：バッジ（スタンプ）は Googleアカウントにつないだ人だけ ためられる。
//   保存先はゲームと同じ Firestore の users/{uid}/data/ishimon-zukan-badges（{ value: JSON, updatedAt, chunks: 0 }）。
//   ログインしていない間の合格は、この端末の localStorage（ishimon-zukan-badges）に記録だけ残し、ログインしたときにまとめて移す。
//   ログインはゲームと同じ Firebase なので、同じブラウザならゲームとログイン状態を共有する。
(function () {
  var KEY = 'ishimon-zukan-badges';
  // iPhoneのブラウザ（Safariなど）で見ているか。ホーム画面のアプリとは保存場所が別で、ブラウザからアプリは開けないので、
  // その人にはボタンより先に「ホーム画面のアイコンから開いてね」を大きく出す（ゲームの中の図鑑・ホーム画面のアプリでは出さない）
  var inGame = window.self !== window.top;
  var isIOS = /iPhone|iPad|iPod/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1);
  var iosBrowser = isIOS && !inGame && !window.navigator.standalone;
  var APP_GO = '<div class="go-app"><div class="go-app-t">📱 ホーム画面の「石モン図鑑」の アイコンを 開いてね</div>' +
    '<div class="go-app-s">同じアカウントなら、ごほうびが とどいているよ。</div></div>';
  var BROWSER_GO = '<a href="/game/" class="go-browser">ホーム画面にない人は ブラウザで遊ぶ →</a>';
  var FB = 'https://www.gstatic.com/firebasejs/10.12.0/';
  var CFG = {
    apiKey: 'AIzaSyCvKcODF_Ge72avPgVERLGm-lw7ksMQrlg',
    authDomain: 'ishimonzukan.firebaseapp.com',
    projectId: 'ishimonzukan',
    storageBucket: 'ishimonzukan.firebasestorage.app',
    messagingSenderId: '701083198465',
    appId: '1:701083198465:web:9f81c6476394ba867d4c00'
  };
  var LEVELS = [
    { n: 25, name: '大博士', icon: '👑' },
    { n: 12, name: '石博士', icon: '🎓' },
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
  function merge(a, b) {
    var m = {}, k;
    for (k in a) m[k] = a[k];
    for (k in b) m[k] = m[k] ? Math.min(m[k], b[k]) : b[k];
    return m;
  }
  function gtagEv(name, params) { try { if (window.gtag) window.gtag('event', name, params || {}); } catch (e) {} }

  // ===== クラウド（Googleアカウント） =====
  var cloud = { ready: false, user: null, badges: null };
  var fb = null, initP = null;
  function init() {
    if (initP) return initP;
    initP = Promise.all([import(FB + 'firebase-app.js'), import(FB + 'firebase-auth.js'), import(FB + 'firebase-firestore.js')])
      .then(function (m) {
        var app = m[0].getApps().length ? m[0].getApp() : m[0].initializeApp(CFG);
        fb = { A: m[1], F: m[2], auth: m[1].getAuth(app), db: m[2].getFirestore(app) };
        return new Promise(function (res) {
          var off = fb.A.onAuthStateChanged(fb.auth, function (u) { off(); res(u); });
        });
      })
      .then(function (u) { cloud.user = u || null; return u ? sync() : null; })
      .catch(function (e) { console.warn('[zukan] cloud', e); })
      .then(function () { cloud.ready = true; return cloud; });
    return initP;
  }
  function ref() { return fb.F.doc(fb.db, 'users', cloud.user.uid, 'data', KEY); }
  // この端末の記録（ログインしていない間の合格）をクラウドに移す。移したら端末からは消す
  // （同じ端末で きょうだいが別のアカウントでログインしても、まざらないように）
  function clearLocal() { try { localStorage.removeItem(KEY); } catch (e) {} }
  function sync() {
    return fb.F.getDoc(ref()).then(function (snap) {
      var c = {};
      if (snap.exists()) { try { c = JSON.parse(snap.data().value || '{}') || {}; } catch (e) {} }
      var m = merge(c, load());
      cloud.badges = m;
      if (count(m) === count(c)) { clearLocal(); return; }
      return fb.F.setDoc(ref(), { value: JSON.stringify(m), updatedAt: Date.now(), chunks: 0 }).then(clearLocal);
    });
  }
  function addBadge(sid) {
    var b = load(); if (!b[sid]) { b[sid] = Date.now(); save(b); }
    if (!cloud.user) return Promise.resolve(false);
    return sync().then(function () { return true; }, function () { return false; });
  }
  function login() {
    if (!fb) return Promise.reject(new Error('not ready'));
    return fb.A.signInWithPopup(fb.auth, new fb.A.GoogleAuthProvider()).then(function (r) {
      cloud.user = r.user;
      gtagEv('zukan_login', {});
      return sync();
    });
  }
  // ログインのおすすめ（子どもはGoogleアカウントを自分で作れないので「おうちの人に たのんでね」）
  function loginBox(title) {
    return '<div class="zl-box">' +
      '<div class="zl-t">' + title + '</div>' +
      '<div class="zl-s">👨‍👩‍👧 <strong>おうちの人に たのんでね。</strong>Googleで ログインすると、バッジが スタンプ帳に たまるよ。ゲームと 同じアカウントなので、どの端末でも 同じスタンプ帳になって、ゲームでも ごほうびが もらえるよ。</div>' +
      '<button type="button" class="zl-btn">Googleで ログイン</button>' +
      '<div class="zl-err" hidden></div>' +
      '<div class="zl-legal">ログインすると、<a href="/terms.html">利用規約</a>と<a href="/privacy.html">プライバシーポリシー</a>に同意したことになります。</div>' +
      '</div>';
  }
  function wireLogin(root, done) {
    var btn = root.querySelector('.zl-btn'), err = root.querySelector('.zl-err');
    if (!btn) return;
    if (!fb) { btn.disabled = true; init().then(function () { btn.disabled = !fb; }); }
    btn.addEventListener('click', function () {
      btn.disabled = true; err.hidden = true;
      login().then(done, function (e) {
        btn.disabled = false;
        if (e && /popup-closed|cancelled/.test(e.code || '')) return;
        err.textContent = 'ログインできませんでした。もう一度 ためしてね。';
        err.hidden = false;
      });
    });
  }

  // ===== 石のページ：クイズ =====
  var quiz = document.getElementById('quiz');
  if (quiz) {
    var sid = quiz.getAttribute('data-sid'), name = quiz.getAttribute('data-name');
    var qs = quiz.querySelectorAll('.qz-q');
    var result = quiz.querySelector('.qz-result');
    var lead = quiz.querySelector('.qz-lead');
    var answered = 0, correct = 0;
    // クイズが近づいたら、裏でログイン状態を調べる（ページを開いた瞬間は読み込まない）
    var startCloud = function () {
      init().then(function () {
        if (cloud.user && cloud.badges && cloud.badges[sid] && lead) {
          // スタンプ帳と同じ「写真の丸＋メダル」で、持っていることをひと目で伝える
          lead.className = 'qz-owned';
          lead.innerHTML = '<span class="qo-stamp" aria-hidden="true"><img src="/images/stones/thumb/' + sid + '.webp" alt="" width="76" height="76"><span class="qo-medal">🎖️</span></span>' +
            '<span class="qo-body"><span class="qo-tag">ゲットずみ！</span>' +
            '<span class="qo-t">' + name + 'バッジを<br>もう持っているよ！</span>' +
            '<span class="qo-s">もう一度ためしてもOK。<a href="/stones/#badge-summary">スタンプ帳を見る</a></span></span>';
        } else if (!cloud.user && lead) {
          lead.insertAdjacentHTML('afterend', '<p class="qz-lock">🔒 バッジを スタンプ帳に ためるには、おうちの人と ログインしてね。</p>');
        }
      });
    };
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (es) {
        if (es.some(function (e) { return e.isIntersecting; })) { io.disconnect(); startCloud(); }
      }, { rootMargin: '900px 0px' });
      io.observe(quiz);
    } else startCloud();

    // ゲームへ戻るボタン（ゲームの中の図鑑ではゲームが「とじる」に置きかえる）
    var gameBtn = '<a class="qz-btn qz-btn-game" href="/game/">🎮 ゲームに もどる</a>';
    var stampBtn = '<a class="qz-btn qz-btn-stamp" href="/stones/#badge-summary">🎖️ スタンプ帳を見る</a>';
    var appNote = '<div class="qz-win-note">ホーム画面に入れたアプリで遊んでいる人は、そのアプリを開いてね。</div>';
    // 称号が上がったときのお祝い（ゲームでもらえるもの）
    var GIFT = {
      3: '🎁 ゲームを開くと「★3以上かくていガチャ」が1かい ひけるよ！',
      12: '🥚 ゲームを開くと「博士のタマゴ」がもらえるよ！ そのあと つぎに撮った石が、キラキラの「ひらめきシャワー」の石モンになるよ。',
      25: '🥚 ゲームを開くと「大博士のタマゴ」と「★4以上かくていガチャ」がもらえるよ！'
    };
    var showWin = function (b, pending) {
      b = b || {};
      var n = count(b), gift = GIFT[n];
      result.className = 'qz-result qz-win';
      result.innerHTML = '<div class="qz-badge" aria-hidden="true">🎖️</div>' +
        '<div class="qz-win-t">ぜんぶ正解！「' + name + 'バッジ」を スタンプ帳に おしたよ！</div>' +
        '<div class="qz-win-n">あつめたバッジ：<strong>' + n + 'こ</strong></div>' +
        '<div class="qz-win-l">' + levelLine(n) + '</div>' +
        (gift ? '<div class="qz-win-gift">' + gift + '</div>' : (level(n) ? '<div class="qz-win-g">ゲームでも同じ称号がもらえるよ</div>' : '')) +
        (pending ? '<div class="qz-win-note">スタンプを保存しています…</div>' : '') +
        (iosBrowser && level(n) ? APP_GO + '<div class="qz-btns">' + stampBtn + '</div>' + BROWSER_GO
          : '<div class="qz-btns">' + (level(n) ? gameBtn + stampBtn : stampBtn + gameBtn) + '</div>' + (level(n) ? appNote : '')) +
        '<div class="qz-win-a"><a href="/stones/">ほかの石のクイズも ちょうせん →</a></div>';
    };
    var finish = function () {
      result.hidden = false;
      if (correct === qs.length) {
        // ログインしているとわかっていれば、保存を待たずに先にお祝いを出す（通信がおそくても止まって見えないように）
        var shown = false;
        if (cloud.user && cloud.badges) {
          var pre = merge(cloud.badges, {}); if (!pre[sid]) pre[sid] = Date.now();
          showWin(pre, true); shown = true;
        } else {
          result.className = 'qz-result qz-win';
          result.innerHTML = '<div class="qz-badge" aria-hidden="true">🎉</div><div class="qz-win-t">ぜんぶ正解！</div>' +
            '<div class="qz-win-note">スタンプを しらべています…</div>' +
            '<div class="qz-btns">' + stampBtn + gameBtn + '</div>';
        }
        var settled = false;
        // 15秒たっても保存が終わらなければ、待つのをやめてボタンを出したままにする
        var timer = setTimeout(function () {
          if (settled) return; settled = true;
          var note = result.querySelector('.qz-win-note');
          if (note) note.textContent = 'スタンプの保存に 時間がかかっています。スタンプ帳を開くと たしかめられるよ。';
        }, 15000);
        init().then(function () { return addBadge(sid); }).then(function (saved) {
          gtagEv('zukan_quiz_clear', { stone: sid, login: saved ? 1 : 0 });
          clearTimeout(timer); settled = true;
          if (saved) { showWin(cloud.badges); return; }
          result.innerHTML = '<div class="qz-badge" aria-hidden="true">🎉</div>' +
            '<div class="qz-win-t">ぜんぶ正解！ さすが博士！</div>' +
            loginBox('🎖️「' + name + 'バッジ」を スタンプ帳に おそう') +
            '<div class="qz-win-a"><a href="/stones/">ほかの石のクイズもやってみる →</a></div>';
          wireLogin(result, function () { showWin(cloud.badges); var lk = quiz.querySelector('.qz-lock'); if (lk) lk.remove(); });
        }, function () {
          clearTimeout(timer); settled = true;
          if (!shown) showWin(merge(load(), {}), false);
        });
      } else {
        result.className = 'qz-result qz-lose';
        result.innerHTML = '<div class="qz-win-t">' + qs.length + '問中 ' + correct + '問 正解！</div>' +
          '<div>ページを読み返して、もう一度ちょうせんしよう。</div>' +
          '<button type="button" class="qz-retry">もう一度ちょうせん</button>';
        result.querySelector('.qz-retry').addEventListener('click', reset);
      }
      result.scrollIntoView({ behavior: 'smooth', block: 'center' });
    };
    var reset = function () {
      answered = 0; correct = 0; result.hidden = true;
      qs.forEach(function (q) {
        q.removeAttribute('data-done');
        q.querySelectorAll('.qz-c').forEach(function (c) { c.disabled = false; c.classList.remove('ok', 'ng', 'show'); });
        q.querySelector('.qz-x').hidden = true;
      });
      quiz.scrollIntoView({ behavior: 'smooth', block: 'start' });
    };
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

  // ===== 一覧ページ：スタンプ帳（台紙ごとに、集めた石・まだの石）と、持っている石のしるし =====
  // 1まいめの台紙（12こ）をぜんぶおすと石博士、2まいめ（13こ）までで大博士（合計25こ）。
  var sum = document.getElementById('badge-summary');
  if (sum) {
    var head = sum.querySelector('.bs-head');
    var cards = sum.querySelectorAll('.st-card'), tabs = sum.querySelectorAll('.st-tab');
    var showCard = function (no) {
      cards.forEach(function (c) { c.hidden = c.getAttribute('data-card') !== String(no); });
      tabs.forEach(function (t) { t.classList.toggle('on', t.getAttribute('data-tab') === String(no)); });
    };
    tabs.forEach(function (t) { t.addEventListener('click', function () { showCard(t.getAttribute('data-tab')); }); });
    // コンプリートした台紙に、ごほうびを受け取りにゲームへ行くボタンを出す。
    //   ゲームの中で開いているとき（iframe）は、ゲーム側が /game へのリンクを受け取って図鑑を閉じる。
    //   iPhoneのブラウザからはホーム画面のアプリを開けないので、アイコンから開く案内を一言そえる。
    var rewardBox = function (card, done) {
      var box = card.querySelector('.st-reward');
      if (!done) { if (box) box.remove(); return; }
      if (box) return;
      box = document.createElement('div');
      box.className = 'st-reward';
      box.innerHTML = iosBrowser ? APP_GO + BROWSER_GO : '<a href="/game/" class="st-reward-btn">🎁 ゲームで ごほうびを受け取る</a>';
      box.querySelector('a').addEventListener('click', function () { gtagEv('go_game_stamp', { card: card.getAttribute('data-card') }); });
      card.querySelector('.st-card-g').insertAdjacentElement('afterend', box);
    };
    var render = function () {
      var b = cloud.user ? (cloud.badges || {}) : {}, n = count(b);
      sum.classList.toggle('locked', !cloud.user);
      cards.forEach(function (card) {
        var size = +card.getAttribute('data-size'), got = 0;
        card.querySelectorAll('.st-slot[data-sid]').forEach(function (s) {
          var has = !!b[s.getAttribute('data-sid')];
          s.classList.toggle('got', has); if (has) got++;
        });
        var done = got >= size;
        card.querySelector('.st-card-n').innerHTML = done ? '🏆 コンプリート' : '<strong>' + got + '</strong> / ' + size;
        card.classList.toggle('complete', done);
        rewardBox(card, done);
      });
      // 台紙のタブ。いつもは1まいめ。1まいめをコンプリートし、2まいめに石が入っていたら2まいめを開く
      var first = sum.querySelector('.st-card[data-card="1"]');
      var hasNext = !!sum.querySelector('.st-card[data-card="2"] .st-slot[data-sid]');
      showCard(first && first.classList.contains('complete') && hasNext ? 2 : 1);
      if (cloud.user) {
        head.innerHTML = '<div class="bs-t">🎖️ 博士バッジ スタンプ帳</div>' +
          '<div class="bs-s">' + (n === 0
            ? '石のページの「博士クイズ」に3問ぜんぶ正解すると、スタンプがおせるよ。'
            : 'あつめたバッジ <strong>' + n + 'こ</strong><br>' + levelLine(n)) + '</div>' +
          '<div class="bs-in">✅ ログイン中：ゲームと同じスタンプ帳だよ <button type="button" class="bs-out">ログアウト</button></div>';
        head.querySelector('.bs-out').addEventListener('click', function () {
          // 同じブラウザのゲームもログアウトになる（ログインを共有しているため）
          if (!window.confirm('ログアウトしますか？\nこのブラウザのゲームも ログアウトになります。スタンプはアカウントに残っているので、また ログインすれば もどります。')) return;
          fb.A.signOut(fb.auth).then(function () { cloud.user = null; cloud.badges = null; render(); });
        });
      } else {
        head.innerHTML = '<div class="bs-t">🎖️ 博士バッジ スタンプ帳</div>' +
          loginBox('🔒 スタンプ帳は、ログインすると 使えるよ');
        wireLogin(head, render);
      }
      document.querySelectorAll('.stone-card').forEach(function (c) {
        var m = (c.getAttribute('href') || '').match(/\/stones\/([\w-]+)\.html/);
        c.classList.toggle('has-badge', !!(m && b[m[1]]));
      });
    };
    head.innerHTML = '<div class="bs-t">🎖️ 博士バッジ スタンプ帳</div><div class="bs-s">よみこみ中…</div>';
    init().then(render);
  }
})();
