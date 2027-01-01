/* ゲームへのボタンが押された回数を、場所ごとにGA4へ送る（全ページ共通）。
   送るイベント：go_game（合計）と、go_game_場所。どのページかは from_page に入る。
   場所：top=画面のいちばん上の帯 / hero=トップページの最初の大きなボタン / mid=記事の途中 /
         bottom=記事の終わり / quiz=博士クイズ / link=文章の中などのリンク
   ボタンに data-place="名前" を付けると、その名前で数える（classより優先）。 */
(function () {
  var PLACES = [
    ['.site-bar-play,.nav-cta,.bar-play', 'top'],
    ['.hero-cta', 'hero'],
    ['.cta-btn,.play-card,.back-home', 'bottom'],
    ['.qz-btn-game,.go-browser,.st-reward-btn', 'quiz']
  ];
  function placeOf(a) {
    if (a.dataset.place) return a.dataset.place;
    for (var i = 0; i < PLACES.length; i++) if (a.matches(PLACES[i][0])) return PLACES[i][1];
    return 'link';
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="/game"]');
    if (!a || typeof gtag !== 'function') return;
    var place = placeOf(a), p = { from_page: location.pathname, place: place };
    gtag('event', 'go_game', p);
    gtag('event', 'go_game_' + place, p);
  });
})();
