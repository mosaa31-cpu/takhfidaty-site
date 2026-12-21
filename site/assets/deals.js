/* تخفيضاتي — العروض الحية
   بيجيب العروض من Worker الرصد (من غير أسعار) ويرسمها في الصفحة.
   العرض اللي يخلص بيختفي من الـJSON، فبيختفي من الصفحة في أول تحديث. */
(function () {
  'use strict';


  var API = 'https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json';
  var TAG = 'takhfidaty00-21';  // no valid Amazon.eg tag yet
  /*KNOWN:START*/
  var KNOWN = {};
  ('B0007TQ9O0,B000G2AWDC,B0019UQDCE,B005A417K8,B0114C1W40,B0114C3GDA,B0114C7JQU,B0114E6PQI,B0114EAKD2,B017MGF0CW,B017MGI0SS,B01A6YFEQO,B01GRV4VDM,B01LI4HJYG,B01M1L2SZY,B074C9F45S,B074KKHCKY,B074KKZ237,B075L6BL61,B0779JLQYH,B078141ML8,B07815C5QP,B078WNJ45J,B0791LDS75,B07D2HQFJQ,B07DBZ2NB7,B07DP1TF93,B07FHDSX74,B07FZPPXHQ,B07PLSDPYN,B07S3VNC2P,B07SNSXNSX,B07WDJXS2H,B07Y8JTWT3,B0824MVHRR,B0838G23M1,B0851PPGNG,B0851QDXHM,B08CCSS2GB,B08DF7WV9M,B08FMPNTYH,B08HVZZ1NH,B08N5WP9NP,B08QW4HSWD,B08QW5RG17,B08QW5S99W,B08RJKM3XQ,B08WJJK4H1,B08WJJMWBP,B08WJNBM6G,B08WJNNBT1,B08WLBLMQL,B091CGGQHY,B091P14JZZ,B0922VCNGZ,B0922YXBFL,B095CLQ1PT,B096L6BZNB,B097BHGXLZ,B099312PS6,B09CM7Q3F7,B09DG9YK7G,B09H6LZR7Y,B09JSQKGXK,B09KRH3ZCR,B09P5FQBRC,B09QCJR992,B09SQ21VHK,B09WXVX2KJ,B09YKTXFY2,B09YXGL9NS,B09YXGW1CG,B0B1YZKM3N,B0B3DPRH8G,B0B4FCGWTS,B0B4WXK7SY,B0B74J1KYK,B0B74JWMQ6,B0B869F993,B0B86B7BP8,B0B86LMYRH,B0B8NYK1YG,B0B9C8MJ2B,B0B9S7Q2WY,B0BFP3WG7K,B0BG51CGK4,B0BL7X1TQY,B0BLCLSTCN,B0BPDZLTBG,B0BR3Z3XDJ,B0BRXSSJNJ,B0BRYBQM3D,B0BRYC4K2Z,B0BS1K37D1,B0BSNTRPCN,B0BTDRX11Z,B0BTFCTVVS,B0BTK1T8FK,B0BTK59Q22,B0BTKBRSL8,B0BTKHR64R,B0BX99Z7D4,B0BXB2CNQ3,B0C2QN3ST9,B0C3WF7KJY,B0C3WG37BW,B0C3WH6HBY,B0C62HNBZK,B0C6CCM8BS,B0C6VL26BY,B0C7JBPS39,B0CB9GFD6R,B0CBLR514R,B0CD1Y9FMQ,B0CD7MLNG1,B0CDQCFLCW,B0CFPHTMDX,B0CFQTJS77,B0CFRHXDD3,B0CFYSF4B5,B0CG5FVBSF,B0CGJKBSH9,B0CJJKD6XG,B0CJQ3N1ZZ,B0CJT488LP,B0CKJB957Z,B0CKLVNXVF,B0CKRYXHZN,B0CKS12X3H,B0CKTS4YB1,B0CKXXRR4P,B0CKXY4FMR,B0CKXZ1ZV4,B0CKY149BL,B0CKY1XTGW,B0CL7GPTTB,B0CN3RCXP6,B0CN5MRZFC,B0CP7NV936,B0CPMY9VR3,B0CQ2VH7NP,B0CQ715WJL,B0CQHPMPD8,B0CR9FP6YC,B0CRHRLG9S,B0CRQ59X4K,B0CSDTXDD1,B0CSDVPRLC,B0CTKFNLL9,B0CTMSQGSL,B0CWMQ3DW4,B0CX8MT2M2,B0CYNZH386,B0CYT8MVYB,B0CYTCQ7T5,B0CYTCZKYD,B0CYTCZZGN,B0CZ8CM9Q4,B0CZ93TF93,B0CZPC5Q53,B0CZPNR7NJ,B0CZPPGYXQ,B0CZS4XSHJ,B0CZS65SM4,B0D1CKXHQX,B0D1CNTP3S,B0D1FQPHYF,B0D2KKQMMF,B0D2R93RLS,B0D3XNZBWQ,B0D3XRMGNQ,B0D3Y1WHMK,B0D3YZWBPZ,B0D54GSJB7,B0D54LD1X6,B0D54LN31L,B0D58FQHJG,B0D5BNX3T5,B0D5D85QWJ,B0D5HQVJ2Y,B0D6VYC5VK,B0D6ZC4V4D,B0D7TDWZVN,B0D854LQLS,B0D967CXLX,B0DB6KB16D,B0DBLYMRMP,B0DC5DYDHL,B0DC5F7P3N,B0DC5FB9BF,B0DG6G915N,B0DHGJ6M8M,B0DHGLZ7ZX,B0DHSL17BN,B0DHVYY7TW,B0DHZRR3X8,B0DHZRRM8V,B0DHZSY6LZ,B0DHZT783P,B0DJ7C1GSW,B0DJ9PTJXX,B0DJDFHDZ9,B0DJDFY1YB,B0DJDGMDTR,B0DJDGW2GV,B0DJDGWRQ7,B0DJDGYKFD,B0DJGLY844,B0DJHHTQ25,B0DKJJDZSF,B0DL4NL2JN,B0DL4NLCT2,B0DL6W4Y4F,B0DL7P31DM,B0DMVJB2V3,B0DN9GD564,B0DNX2MRHF,B0DP19J2GV,B0DPDY9TWD,B0DPX35HGH,B0DQ8NBK5N,B0DQ92GTXZ,B0DQ96HKQC,B0DQD8DL4W,B0DQKXVKGG,B0DRLKMRL8,B0DRS14H5V,B0DRV2BXFG,B0DT76TG57,B0DVT6LYZD,B0DVZMWYMM,B0DVZQ9MFH,B0DWLVD4HN,B0DWVBRL5Q,B0DXQYHNR8,B0DXRRVF3T,B0DYL94TG1,B0F1WSSCXR,B0F1WZXCWZ,B0F1X116KB,B0F2B59JK5,B0F2BBJRKG,B0F2BZ2WH1,B0F2C7TZMJ,B0F2F8WZ29,B0F2FF52BW,B0F2FWVJ1H,B0F2G3NTLY,B0F2G3Z8R4,B0F2GBHVW3,B0F2GDTCW9,B0F337L92G,B0F3387J16,B0F4DP5FSY,B0F575P3VS,B0F5797DMW,B0F5ZW8J7V,B0F6LTDN2Z,B0F7M2CXNP,B0F846FTPG,B0F8471XTD,B0F88DB4FQ,B0F88F62TC,B0F948M3LF,B0F9ZYQR3K,B0FBSD58B9,B0FCMDGP31,B0FD9Q8C7R,B0FFNGQGB8,B0FGVSYWXP,B0FGVTJS64,B0FGVX8NGD,B0FH6X6Z3T,B0FJMJSCZR,B0FK44KGPQ,B0FK6CC71N,B0FK6N11ZX,B0FKBWS861,B0FKHPTJ8P,B0FKJ2Q2W3,B0FKZMVSVH,B0FM6YPD87,B0FNX6SSYY,B0FP1WPMBW,B0FP2FNW8V,B0FP2GW883,B0FPRFJFM1,B0FR67HWRD,B0FSSRXFRT,B0FSSWYTJC,B0FSSZ6DF4,B0FSTC4FM7,B0FT2WT32G,B0FT2WT8XY,B0FT2WV79H,B0FT2WZ5G7,B0FT33K4QR,B0FT35VWCR,B0FT35ZSZJ,B0FT3PB33K,B0FT3VFV3T,B0FT3XYB7L,B0FT3YW87H,B0FT3YW8NM,B0FT3Z1FJS,B0FT3Z5H3Y,B0FT3Z7X5Q,B0FT3ZGGWM,B0FT419172,B0FT41HJGL,B0FT41HYTD,B0FT421DLW,B0FT42DVS7,B0FT42HH6M,B0FT42WXZV,B0FT43TTK4,B0FT44LQYV,B0FT48NPS7,B0FTG42D74,B0FVC9M8SP,B0FVCHGSR8,B0FVCWBDTG,B0FVF4TYJZ,B0FVFT5D7T,B0FVFTB783,B0FVFV83WV,B0FVFV98S4,B0FVX8GB5G,B0FVX9LS7T,B0FVX9TQRX,B0FVXFXDL6,B0FVXFYKKL,B0FVXG5DC9,B0FVXGLPST,B0FVXGNCPB,B0FVXGWG5B,B0FVXGZ89Q,B0FVXHBWNB,B0FVXHGNPR,B0FW224X65,B0FW291X3T,B0FW2RGQDR,B0FW2ZSCCJ,B0FW35Z8YY,B0FW3DH9MK,B0FW3P3RQ7,B0FW3QBNG5,B0FW3VP18D,B0FW3YL7J6,B0FW46Z2S5,B0FW514CYC,B0FW54NPY8,B0FW6STWKF,B0FW7DM8PB,B0FW7G475Z,B0FW7VJK58,B0FW86ZL7J,B0FW8P1DPW,B0FW8WGSYL,B0FWD8ZS35,B0FWD9LQ59,B0FWDC244M,B0FWVCJM2S,B0FXBJDMHK,B0FXH3K7CX,B0FY3JM5RL,B0FYJM768S,B0FYJQHL2P,B0G2Y9747B,B0G4WJVHKB,B0G53L24DF,B0G5J6M5ZT,B0G6DQ57QT,B0G6F8BS3G,B0G6FJQVHB,B0G6FR49DM,B0G6FRG83T,B0GK9W711M,B0GKK6WPXD,B0GL8N9VKD,B0GL8PVDRR,B0GL8Q1P3G,B0GL8SB7V7,B0GL8T15CJ,B0GL8TB3ZZ,B0GL8WCTSC,B0GL911VX2,B0GL91NRTM,B0GL95KKMY,B0GL98D3XN,B0GL9H3D3D,B0GNLHD8GN,B0GPKV5SP5,B0GS9P33BN,B0GSKSC9FH,B0GXBS4VZS,B0GXBTW6C2,B0GXXR5L93,B0GY96Q6HJ,B0GYP9K7GJ,B0GYPHYL3T,B0GYZ9D343,B0GZ4HHQQF,B0GZPSLY6P,B0GZPVDYRK,B0H29G89V7,B0H2HSF7VV,B0H2HWZ94V,B0H2HYK881,B0H2HZ8RDC,B0H2JSQ9NB,B0H2SFKTY4,B0H3T6PWSW,B0H3T6WV8M,B0H3T9KBMH,B0H41LXBGQ,B0H55C41SH,B0H6C8F9ZV,B0H83GNPC6,B0H83MPP5R,B0H8SM29M8,B0H9DMB2YB,B0H9DVFHY1,B0H9DVRJPV,B0HBX8YCQ2,B0HBXLCNP2,B0HDX4BJCQ,B0HF6KYM3C,B0HFB38CVT,B0HFBMJQH7,B0HFG8PRF3,B0HFGGRHGV,B0HFGHKGYL,B0HFK2TJWY,B0HHFHYKL7,B0HJ3T791Y,B0HK1FLZDL,B0HKN2ZQNF,B0HKN36MF4,B0HKTDWP4L,B0HLPLTF93,B0HLPW8D67,B0HLQ3PHMS,B0HM5985QS,B0HMXCW1Y9,B0HN3S89M6,B0HN5KXTVX,B0HNH1L5RB,B0HNHBLJRT,B0HNXZ649B,B0HNXZZXFD,B0HP1Y9HWP,B0HQ17ZVGH,B0HQ1MNHNJ,B0HQDLWXNN,B0HQF5L9CK,B0HQWR84FG,B0HQWVFKN4,B0HQWZBBGD,B0HQXCJ5FR,B0HR7J1P57,B0HRDYTR6X,B0HRF35JDP,B0HRV4XMH7,B0HRV83VYN').split(',').forEach(function (a) { KNOWN[a] = 1; });
  /*KNOWN:END*/
  /* The deals API stores titles with HTML entities already escaped (e.g. &#x27;),
     so a card title rendered as text showed the entity literally. Decode once. */
  function decodeEnt(s) {
    return String(s == null ? '' : s)
      .replace(/&#x([0-9a-fA-F]+);/g, function (_, h) { return String.fromCharCode(parseInt(h, 16)); })
      .replace(/&#(\d+);/g, function (_, d) { return String.fromCharCode(parseInt(d, 10)); })
      .replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&apos;/g, "'")
      .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
  }
  /* أسماء عربية للعروض اللي عنوانها لاتيني. الخريطة بتتولد في البيلد
     (data/title_ar.json -> site/assets/title_ar.json)، فكل اسم بيترجم مرة واحدة بس.
     لو الخريطة مش موجودة أو الطلب فشل، بنعرض العنوان زي ما هو. */
  var AR_URL = '/assets/title_ar.json';
  var TK_AR = {};
  /* عزل النص اللاتيني جوه الاسم العربي، وإلا المتصفح بيعيد ترتيب الكلمات */
  var LATIN_RUN = /[A-Za-z0-9][A-Za-z0-9&+.\/'\u2019-]*(?:[ ][A-Za-z0-9][A-Za-z0-9&+.\/'\u2019-]*)*/g;
  function bidi(s) {
    return String(s == null ? '' : s).replace(LATIN_RUN, function (m) { return '\u2066' + m + '\u2069'; });
  }
  function titleOf(t) {
    var raw = String(t == null ? '' : t);
    var dec = decodeEnt(raw);
    return bidi(TK_AR[raw] || TK_AR[dec] || dec);
  }
  function loadAr() {
    try {
      return fetch(AR_URL).then(function (r) {
        return r.ok ? r.json() : {};
      }).then(function (m) {
        if (m && typeof m === 'object') TK_AR = m;
      }).catch(function () {});
    } catch (e) { return Promise.resolve(); }
  }


  var AMZ = 'https://www.amazon.eg/dp/';
  var PAGE = 48;
  var REFRESH_MS = 60000;




  var CAT_LABEL = {
    fashion: 'أزياء',
    beauty: 'تجميل',
    office: 'مكتبية',
    arts: 'فنون وحرف',
    health: 'صحة وعناية',
    pets: 'حيوانات أليفة',
    tools: 'أدوات',
    garden: 'حديقة',
    toys: 'ألعاب',
    sports: 'رياضة',
    home: 'المنزل',
    electronics: 'إلكترونيات',
    kids: 'أطفال',
    care: 'عناية',
    grocery: 'بقالة',
    other: 'أقسام تانية'
  };
  var CAT_ORDER = ['fashion', 'electronics', 'home', 'beauty', 'sports', 'kids', 'grocery', 'office', 'arts', 'health', 'pets', 'tools', 'garden', 'toys', 'care', 'other'];


  var GUIDE = {
    electronics: '/articles/charger-guide',
    home: '/articles/warranty-guide',
    sports: '/articles/warranty-guide',
    kids: '/articles/fake-reviews',
    care: '/articles/online-returns',
    grocery: '/articles/grocery-online',
    other: '/articles/real-discount'
  };


  var grid = document.getElementById('live-grid');
  if (!grid) return;
  var statusEl = document.getElementById('live-status');
  var moreBtn = document.getElementById('live-more');
  var filterWrap = document.getElementById('live-filters');
  var searchEl = document.getElementById('live-q');
  var statCount = document.getElementById('stat-count');
  var statCats = document.getElementById('stat-cats');
  var statUpdated = document.getElementById('stat-updated');


  var all = [];
  var view = [];
  var shown = 0;
  var cat = 'all';
  var q = '';
  var signature = '';


  // /deals?cat=fashion -> open with that filter already on
  try {
    var preset = new URLSearchParams(location.search).get('cat');
    if (preset && CAT_LABEL[preset]) cat = preset;
  } catch (e) {}


  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }


  function ar(n) {
    return String(n).replace(/\d/g, function (d) { return '٠١٢٣٤٥٦٧٨٩'[+d]; });
  }


  function ago(sec) {
    if (!sec) return '—';
    var m = Math.round((Math.floor(Date.now() / 1000) - sec) / 60);
    if (m < 1) return 'دلوقتي';
    if (m < 60) return 'من ' + ar(m) + ' دقيقة';
    var h = Math.round(m / 60);
    if (h < 24) return 'من ' + ar(h) + ' ساعة';
    return 'من ' + ar(Math.round(h / 24)) + ' يوم';
  }


  function clock(sec) {
    try {
      return new Date(sec * 1000).toLocaleTimeString('ar-EG', { hour: '2-digit', minute: '2-digit' });
    } catch (e) {
      return '';
    }
  }


  function isVerifiedFresh(asin, maxAgeSec) {
    var card = document.querySelector('#live-grid .deal[data-asin="' + String(asin || '').toUpperCase() + '"]');
    if (!card) return false;
    if (card.getAttribute('data-verified') !== 'fresh') return false;
    var age = Number(card.getAttribute('data-verified-age'));
    return Number.isFinite(age) ? age <= (maxAgeSec || 900) : true;
  }
  window.TK_isVerified = isVerifiedFresh;


  function annotate() {
    var cards = document.querySelectorAll('#live-grid .deal[data-asin]');
    for (var i = 0; i < cards.length; i++) {
      var a = cards[i].getAttribute('data-asin');
      var v = VERIFIED[String(a || '').toUpperCase()];
      if (!v) { cards[i].setAttribute('data-verified', 'unverified'); continue; }
      cards[i].setAttribute('data-verified', v.age <= FRESH_SEC ? 'fresh' : 'stale');
      cards[i].setAttribute('data-verified-age', String(v.age));
      if (v.source) cards[i].setAttribute('data-price-source', v.source);
    }
  }


  function card(d) {
    var art = el('article', 'deal');
    art.setAttribute('data-asin', d.asin);
    var media = el('div', 'deal-media');
    var img = document.createElement('img');
    if (/^https:\/\/m\.media-amazon\.com\//i.test(d.img)) img.crossOrigin = 'anonymous';
    img.src = d.img;
    img.alt = titleOf(d.title);
    img.loading = 'lazy';
    img.decoding = 'async';
    img.width = 300;
    img.height = 300;
    img.addEventListener('error', function () { img.classList.add('is-loaded'); media.style.display = 'none'; });
    img.addEventListener('load', function () { img.classList.add('is-loaded'); });
    if (img.complete) img.classList.add('is-loaded');
    setTimeout(function () { img.classList.add('is-loaded'); }, 2500);
    media.appendChild(img);
    art.appendChild(media);


    var body = el('div', 'deal-body');
    body.appendChild(el('span', 'chip', CAT_LABEL[d.cat] || CAT_LABEL.other));
    body.appendChild(el('h2', 'deal-title live-title', titleOf(d.title)));
    body.appendChild(el('p', 'live-note', 'السعر والحالة على أمازون، وبيتغيروا في أي وقت.'));


    var a = document.createElement('a');
    a.className = 'btn btn-deal';
    if (KNOWN[d.asin]) {
      a.href = '/p/' + d.asin;
    } else {
      a.href = '/go/' + d.asin;   // counted by the go worker, which adds the tag
      a.target = '_blank';
      a.rel = 'nofollow sponsored noopener';
    }
    a.textContent = 'شوف السعر على أمازون';
    body.appendChild(a);


    var sh = el('button', 'btn btn-share', 'شارك');
    sh.type = 'button';
    sh.setAttribute('aria-label', 'شارك العرض');
    sh.addEventListener('click', function () {
      var u = location.origin + '/p/' + d.asin;
      if (window.tkShare) window.tkShare(u, d.title);
    });
    body.appendChild(sh);


    var guide = GUIDE[d.cat] || GUIDE.other;
    if (guide) {
      var g = document.createElement('a');
      g.className = 'deal-guide';
      g.href = guide;
      g.textContent = 'اقرأ قبل ما تشتري';
      body.appendChild(g);
    }


    art.appendChild(body);
    return art;
  }


  var page = 1;
  var pagerEls = ['live-pager-top', 'live-pager'].map(function (id) { return document.getElementById(id); }).filter(Boolean);
  var clearBtn = document.getElementById('live-q-clear');
  var luckyEl = document.getElementById('live-lucky');
  if (luckyEl) luckyEl.addEventListener('click', lucky);


  var amzCard = document.getElementById('amz-search');
  var amzLink = document.getElementById('amz-search-link');
  var amzNote = document.getElementById('amz-search-note');


  // Arabic search normalisation: أ/إ/آ -> ا, ة -> ه, ى -> ي, and drop tashkeel,
  // tatweel and zero-width marks, so «مكنسه» finds «مكنسة» and «اديداس» finds «أديداس».
  var AR_MAP = { '\u0623': '\u0627', '\u0625': '\u0627', '\u0622': '\u0627', '\u0629': '\u0647', '\u0649': '\u064a', '\u0624': '\u0648', '\u0626': '\u064a' };
  function norm(s) {
    return String(s == null ? '' : s)
      .toLowerCase()
      .replace(/[\u064b-\u0652\u0670\u0640\u200c\u200d\u200e\u200f]/g, '')
      .replace(/[\u0623\u0625\u0622\u0629\u0649\u0624\u0626]/g, function (c) { return AR_MAP[c] || c; })
      .replace(/\s+/g, ' ')
      .trim();
  }


  function haystack(d) {
    return norm(titleOf(d.title) + ' ' + (d.title || '') + ' ' + (CAT_LABEL[d.cat] || '') + ' ' + (d.asin || ''));
  }


  function totalPages() {
    return Math.max(1, Math.ceil(view.length / PAGE));
  }


  function readUrl() {
    try {
      var p = new URLSearchParams(location.search);
      var c = p.get('cat');
      if (c && CAT_LABEL[c]) cat = c;
      var qq = p.get('q');
      if (qq) { q = qq; if (searchEl) searchEl.value = qq; }
      var pg = parseInt(p.get('page'), 10);
      page = (pg > 0) ? pg : 1;
    } catch (e) { page = 1; }
    syncClear();
  }


  function writeUrl(push) {
    try {
      var qs = [];
      if (cat && cat !== 'all') qs.push('cat=' + encodeURIComponent(cat));
      if (q.trim()) qs.push('q=' + encodeURIComponent(q.trim()));
      if (page > 1) qs.push('page=' + page);
      var url = location.pathname + (qs.length ? '?' + qs.join('&') : '');
      if (push) history.pushState({ page: page, cat: cat, q: q }, '', url);
      else history.replaceState({ page: page, cat: cat, q: q }, '', url);
    } catch (e) {}
  }


  function syncClear() {
    if (clearBtn) clearBtn.hidden = !q.trim();
  }


  function apply(resetPage) {
    if (resetPage) page = 1;
    var needle = norm(q.trim());
    view = all.filter(function (d) {
      if (cat !== 'all' && d.cat !== cat) return false;
      if (needle && haystack(d).indexOf(needle) === -1) return false;
      return true;
    });
    renderPage();
    writeUrl(false);
    syncClear();
  }




  // Amazon search card: always under the local results, tag comes from the same TAG source.
  function updateAmazonCard() {
    if (!amzCard || !amzLink) return;
    var needle = q.trim();
    var url = 'https://www.amazon.eg/';
    if (needle) url = 'https://www.amazon.eg/s?k=' + encodeURIComponent(needle);
    if (TAG) url += (url.indexOf('?') >= 0 ? '&' : '?') + 'tag=' + encodeURIComponent(TAG);
    amzLink.setAttribute('href', url);
    amzLink.textContent = needle ? 'ابحث عن «' + needle + '» على أمازون' : 'ابحث على أمازون';
    var noLocal = needle && view.length === 0;
    if (amzNote) {
      if (noLocal) {
        amzNote.textContent = 'مفيش نتائج محلية لـ«' + needle + '». جرّب تدوّر عليها على أمازون.';
        amzNote.hidden = false;
      } else {
        amzNote.textContent = '';
        amzNote.hidden = true;
      }
    }
    if (noLocal) {
      amzCard.classList.add('is-empty');
    } else {
      amzCard.classList.remove('is-empty');
    }
  }




  // Feed loading with a hard timeout, one retry, and a last-good copy from
  // localStorage so a slow or failing API never leaves the page empty.
  function loadFeed() {
    var KEY = 'tk_feed_v1';
    function cached() {
      try {
        var raw = localStorage.getItem(KEY);
        if (!raw) return null;
        var o = JSON.parse(raw);
        if (!o || !o.t || !o.data) return null;
        if (Date.now() - o.t > 24 * 3600 * 1000) return null;
        return o.data;
      } catch (e) { return null; }
    }
    function keep(data) {
      try { localStorage.setItem(KEY, JSON.stringify({ t: Date.now(), data: data })); } catch (e) {}
    }
    function attempt(ms) {
      return new Promise(function (resolve, reject) {
        var done = false, ctl = null;
        try { ctl = new AbortController(); } catch (e) {}
        var timer = setTimeout(function () {
          if (done) return;
          done = true;
          try { if (ctl) ctl.abort(); } catch (e) {}
          reject(new Error('timeout'));
        }, ms);
        var opts = { cache: 'no-store' };
        if (ctl) opts.signal = ctl.signal;
        fetch(API, opts).then(function (r) {
          if (!r.ok) throw new Error('HTTP ' + r.status);
          return r.json();
        }).then(function (d) {
          if (done) return;
          done = true; clearTimeout(timer); resolve(d);
        }, function (e) {
          if (done) return;
          done = true; clearTimeout(timer); reject(e);
        });
      });
    }
    return attempt(8000).catch(function () {
      return attempt(5000);
    }).then(function (d) {
      keep(d);
      return d;
    }).catch(function (err) {
      var c = cached();
      if (c) {
        try { console.warn('feed: upstream failed, serving the cached copy'); } catch (e) {}
        return c;
      }
      throw err;
    });
  }


  function renderPage() {
    var tp = totalPages();
    if (page > tp) page = tp;
    if (page < 1) page = 1;
    var start = (page - 1) * PAGE;
    var end = Math.min(start + PAGE, view.length);
    grid.classList.remove('is-loading');
    grid.removeAttribute('aria-busy');
    grid.textContent = '';
    for (var i = start; i < end; i++) grid.appendChild(card(view[i]));
    annotate();
    moreBtn.hidden = true;
    updateStatus(start, end);
    updateAmazonCard();
    buildPager(tp);
    try { document.dispatchEvent(new Event('tk:refresh')); } catch (e) {}
  }


  function pageBtn(label, target, cls) {
    var b = el('button', cls, label);
    b.type = 'button';
    b.addEventListener('click', function () { goPage(target); });
    return b;
  }


  function calm() {
    try { return window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; }
  }


  function goPage(n) {
    page = n;
    renderPage();
    writeUrl(true);
    var top = grid.getBoundingClientRect().top + window.scrollY - 90;
    if (calm()) { window.scrollTo(0, top); return; }
    try { window.scrollTo({ top: top, behavior: 'smooth' }); } catch (e) { window.scrollTo(0, top); }
  }


  function lucky() {
    // «فاجئني» بيفتح صفحة المنتج على موقعنا بس: الكارت اللي مالهوش صفحة بيتستبعد
    var pool = ((view && view.length) ? view : all).filter(function (d) { return KNOWN[d.asin]; });
    if (!pool.length) return;
    var d = pool[Math.floor(Math.random() * pool.length)];
    location.href = '/p/' + d.asin;
  }


  function buildPager(tp) {
    pagerEls.forEach(function (p) { p.textContent = ''; p.hidden = tp <= 1; });
    if (tp <= 1) return;


    var nums = [];
    if (tp <= 7) {
      for (var i = 1; i <= tp; i++) nums.push(i);
    } else {
      nums.push(1);
      var from = Math.max(2, page - 1), to = Math.min(tp - 1, page + 1);
      if (from > 2) nums.push('\u2026');
      for (var j = from; j <= to; j++) nums.push(j);
      if (to < tp - 1) nums.push('\u2026');
      nums.push(tp);
    }


    pagerEls.forEach(function (p) {
      var prev = pageBtn('السابق', page - 1, 'pager-btn pager-prev');
      prev.disabled = page <= 1;
      prev.setAttribute('aria-label', 'الصفحة السابقة');
      p.appendChild(prev);


      nums.forEach(function (n) {
        if (n === '\u2026') { p.appendChild(el('span', 'pager-gap', '\u2026')); return; }
        var b = pageBtn(ar(n), n, 'pager-btn pager-num' + (n === page ? ' is-active' : ''));
        b.setAttribute('aria-label', 'صفحة ' + ar(n) + ' من ' + ar(tp));
        if (n === page) b.setAttribute('aria-current', 'page');
        p.appendChild(b);
      });


      var next = pageBtn('التالي', page + 1, 'pager-btn pager-next');
      next.disabled = page >= tp;
      next.setAttribute('aria-label', 'الصفحة التالية');
      p.appendChild(next);


      var info = el('span', 'pager-info', 'صفحة ' + ar(page) + ' من ' + ar(tp));
      p.appendChild(info);
    });
  }


  function actBtn(label, cls, onClick) {
    var b = el('button', cls, label);
    b.type = 'button';
    b.addEventListener('click', onClick);
    b.style.marginInlineStart = '8px';
    return b;
  }


  function syncFilters() {
    Array.prototype.forEach.call(filterWrap.querySelectorAll('.filter'), function (b) {
      b.setAttribute('aria-pressed', String((b.getAttribute('data-filter') || 'all') === cat));
    });
  }


  function resetAll() {
    cat = 'all';
    q = '';
    if (searchEl) searchEl.value = '';
    syncFilters();
    apply(true);
  }


  function updateStatus(start, end) {
    statusEl.textContent = '';
    statusEl.hidden = false;
    if (view.length === 0) {
      if (q.trim()) {
        statusEl.textContent = 'مفيش نتائج لـ«' + q.trim() + '».';
      } else if (all.length) {
        statusEl.textContent = 'مفيش عروض في القسم ده دلوقتي.';
      } else {
        statusEl.textContent = 'مفيش عروض شغالة دلوقتي — الصفحة بتتحدّث لوحدها أول ما يرصد البوت عروض جديدة.';
      }
      if (all.length) {
        if (q.trim()) statusEl.appendChild(actBtn('امسح البحث', 'btn btn-ghost btn-sm', function () {
          q = ''; if (searchEl) searchEl.value = ''; apply(true);
        }));
        statusEl.appendChild(actBtn('شوف كل العروض', 'btn btn-primary btn-sm', resetAll));
      }
      return;
    }
    statusEl.textContent = 'بيتم عرض ' + ar(start + 1) + '–' + ar(end) + ' من ' + ar(view.length) + ' عرض';
  }


  function buildFilters() {
    var counts = {};
    all.forEach(function (d) { counts[d.cat] = (counts[d.cat] || 0) + 1; });
    var cats = CAT_ORDER.filter(function (c) { return counts[c]; });
    if (cat !== 'all' && !counts[cat]) cat = 'all';  // preset for a category that has nothing right now
    filterWrap.textContent = '';
    var b = el('button', 'filter', 'كل الأقسام (' + ar(all.length) + ')');
    b.type = 'button';
    b.setAttribute('data-filter', 'all');
    b.setAttribute('aria-pressed', String(cat === 'all'));
    filterWrap.appendChild(b);
    cats.forEach(function (c) {
      var btn = el('button', 'filter', (CAT_LABEL[c] || c) + ' (' + ar(counts[c]) + ')');
      btn.type = 'button';
      btn.setAttribute('data-filter', c);
      btn.setAttribute('aria-pressed', String(cat === c));
      filterWrap.appendChild(btn);
    });
    statCats.textContent = ar(cats.length);
  }


  function load(first) {
    // لو الصفحة فيها كروت مبعوتة من السيرفر، سطر الحالة بتاعها أدق من «بنحمّل»
    if (first && !document.querySelectorAll('article.deal').length) statusEl.textContent = 'بنحمّل العروض…';
    loadFeed()
      .then(function (data) {
        var deals = (data && data.deals) || [];
        var seen = {};
        deals = deals.filter(function (d) {
          if (!d || !d.asin || seen[d.asin]) return false;
          seen[d.asin] = 1;
          // no brand-only titles, no uncategorised products, no missing images
          if (!d.title || d.title.trim().split(/\s+/).length < 3) return false;
          if (!d.cat || d.cat === 'other') return false;
          if (!d.img) return false;
          return true;
        });
        // newest detected first, then most recently seen, then a stable tiebreak
        deals.sort(function (a, b) {
          var f = (b.first || 0) - (a.first || 0);
          if (f) return f;
          var sn = (b.seen || 0) - (a.seen || 0);
          if (sn) return sn;
          return String(a.asin) < String(b.asin) ? -1 : 1;
        });
        var sig = data.generated_at + ':' + deals.length + ':' + (deals[0] ? deals[0].asin : '');
        all = deals;
        statCount.textContent = ar(deals.length);
        statUpdated.textContent = clock(data.generated_at) || 'الآن';
        if (sig !== signature || first) {
          signature = sig;
          buildFilters();
          apply(false);
        } else {
          updateStatus();
        }
      })
      .catch(function () {
        // نداء واحد كمان قبل ما نعلن الفشل: أغلب الفشل بيبقى شبكة لسه صاحية
        if (first && !load.retried) {
          load.retried = true;
          setTimeout(function () { load(false); }, 1500);
          return;
        }
        // الصفحة فيها كروت مبعوتة من السيرفر: منقولش للزائر «مش قادرين» وفيه عروض قدامه
        var rendered = document.querySelectorAll('article.deal').length;
        if (first && !rendered) {
          statusEl.textContent = 'مش قادرين نجيب العروض دلوقتي. ';
          var ch = el('a', 'btn btn-primary btn-sm', 'القناة على تليجرام');
          ch.href = 'https://t.me/takhfidaty_eg';
          ch.target = '_blank';
          ch.rel = 'noopener';
          ch.style.marginInlineStart = '8px';
          var arch = el('a', 'btn btn-ghost btn-sm', 'أرشيف العروض');
          arch.href = '/archive';
          arch.style.marginInlineStart = '8px';
          statusEl.appendChild(ch);
          statusEl.appendChild(arch);
        }
      });
  }


  filterWrap.addEventListener('click', function (e) {
    var t = e.target.closest ? e.target.closest('.filter') : null;
    if (!t) return;
    cat = t.getAttribute('data-filter') || 'all';
    syncFilters();
    apply(true);
  });


  var timer = null;
  searchEl.addEventListener('input', function () {
    q = searchEl.value;
    syncClear();
    clearTimeout(timer);
    timer = setTimeout(function () { apply(true); }, 180);
  });


  searchEl.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { q = ''; searchEl.value = ''; apply(true); }
  });


  if (clearBtn) clearBtn.addEventListener('click', function () {
    q = '';
    searchEl.value = '';
    searchEl.focus();
    apply(true);
  });


  window.addEventListener('popstate', function () {
    readUrl();
    syncFilters();
    apply(false);
  });


  document.addEventListener('visibilitychange', function () {
    if (!document.hidden) load(false);
  });


  readUrl();
  loadAr().then(function () { load(true); });
  setInterval(function () { if (!document.hidden) load(false); }, REFRESH_MS);
})();
