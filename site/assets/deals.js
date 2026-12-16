/* تخفيضاتي — العروض الحية
   بيجيب العروض من Worker الرصد (من غير أسعار) ويرسمها في الصفحة.
   العرض اللي يخلص بيختفي من الـJSON، فبيختفي من الصفحة في أول تحديث. */
(function () {
  'use strict';

  var API = 'https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json';
  var TAG = 'takhfidaty00-21';  // no valid Amazon.eg tag yet
  /*KNOWN:START*/
  var KNOWN = {};
  ('B000G24LZM,B00CM9GB8M,B00KGTUDDE,B00SF449FK,B00WW75U36,B0114C1W40,B0114C7JQU,B0114E6PQI,B0114EAKD2,B018PPGH26,B01DEW66WQ,B01GRV4VDM,B072LQGD3G,B0743Y8LMV,B075L6BL61,B07G9LQFJ8,B07N7TXPYW,B07QF2TVNK,B07RG98X2R,B07S4BBC8C,B07S6NW55Y,B07S9S8NBK,B07SD191SK,B07SNSXNSX,B07V2JRQML,B07X6R3ZN5,B07XX6K4PP,B084R38VVN,B086TSPJN7,B087DF5PC4,B088HGY89N,B089Z71KXK,B08BJ17NM2,B08GP1TQXT,B08HH7TMVQ,B08HVZB6JH,B08LNYTCL3,B08N5WP9NP,B08RJKM3XQ,B08WJN1SKB,B08WJNBM6G,B08WLBLMQL,B08WLCSL7B,B08YY1WQRQ,B08ZNRFQBM,B091699HRD,B09169GR48,B091CGGQHY,B093FTF7LZ,B095CLQ1PT,B09685DC89,B096L529WR,B096L62MRP,B097F1CYRQ,B097KHGT4D,B099312PS6,B09B2VWM4G,B09BRHWM5C,B09DG9YK7G,B09H6LZR7Y,B09KCMHQ53,B09KQP311K,B09KRH3ZCR,B09NGHGRL9,B09QCJQX78,B09SQ21VHK,B09W4DVHQK,B09YXGL9NS,B0B1ZV2VBJ,B0B221L46H,B0B3DPRH8G,B0B3F5G6RX,B0B3RVZ2SC,B0B59SWP4F,B0B68Y853W,B0B6FV8RTB,B0B74J1KYK,B0B74JWMQ6,B0B86LMYRH,B0B8NYK1YG,B0B8TY9H2Z,B0B9S7Q2WY,B0BCRTC5CR,B0BJY3CX6N,B0BLCKJNJB,B0BLCLD8Z5,B0BLCTZCLK,B0BMWGCJSG,B0BNNFQWDP,B0BNWCY54Q,B0BNWDJZTZ,B0BNWDS6FL,B0BNWGNZN5,B0BPCL9L4H,B0BPR1P2LH,B0BPR2J38F,B0BPR34ZRR,B0BPX8QK7V,B0BQGGQQJ6,B0BRN5BYWF,B0BT9SRKZC,B0BTK1T8FK,B0BTK59Q22,B0BTKHR64R,B0BX98GX77,B0BX98PXK2,B0BYT7W8GX,B0BYXZH3R9,B0BZLLMVRJ,B0C1VWC8Q2,B0C2NHM3R5,B0C3312PMR,B0C3786HVM,B0C3JDP5WW,B0C3WF7KJY,B0C3WGKV7G,B0C49Y4YXF,B0C62HNBZK,B0C62J6J5H,B0C6B5Q9GR,B0C9MG1GT8,B0C9QT4145,B0CDQ94526,B0CDQC8R3P,B0CFPHTMDX,B0CFVHVS1W,B0CFYSF4B5,B0CHXHWYKH,B0CJFQM4RK,B0CJV59FMC,B0CKJ8HWFX,B0CKJYSNHM,B0CKRZTJ63,B0CKXS161W,B0CKXY4FMR,B0CKY14JS4,B0CKY33T6V,B0CKZZV8BW,B0CL7GPTTB,B0CLKR5R4X,B0CMD3HK3H,B0CMD65JSF,B0CMTGFZ7C,B0CN7JGRK4,B0CP7NV936,B0CP855HDX,B0CPJRT22K,B0CQ2VH7NP,B0CQ2X9XLW,B0CQHPMPD8,B0CR5PZRNY,B0CSG9ZYY2,B0CVSH2XMM,B0CX8MT2M2,B0CX8Y3CMG,B0CXPTF753,B0CYM1GCP7,B0CYQ5M6MQ,B0CYXCWBZD,B0CZ94NRQW,B0CZLMYN8M,B0D1FQPHYF,B0D2LX7D4Y,B0D2R3QZ71,B0D2R6C4HK,B0D31XKLM1,B0D429542W,B0D4B1S9G3,B0D4DHXQSN,B0D4TRSBVH,B0D54KYQ6Q,B0D54QVKC9,B0D5BNLH2D,B0D5J3QPDG,B0D5WY3Y45,B0D69G81GN,B0D7TDWZVN,B0D8NNZNFZ,B0D8V9XFBS,B0D922WTZW,B0D94Q2VLQ,B0D9HVHT77,B0DBGB526R,B0DBGFKQWN,B0DBLYMRMP,B0DC5DYDHL,B0DC5F7P3N,B0DC5FB9BF,B0DCGHDXGV,B0DCVRVWB7,B0DD87JP11,B0DFGF6R1Y,B0DHGH1Y5R,B0DHGV7SSP,B0DHX5WMB4,B0DHZJLPHJ,B0DHZRR3X8,B0DHZSY6LZ,B0DHZTK7BX,B0DHZWDG1S,B0DJ9MS449,B0DJ9PTJXX,B0DJC3BBJL,B0DJDGPVF9,B0DJDGTSDX,B0DJHHTQ25,B0DK5K92SS,B0DK6P5L2V,B0DL6L7TTY,B0DL6W4Y4F,B0DL6WRZHV,B0DL6ZMT16,B0DL7GJRM3,B0DL7MT14Q,B0DL7P31DM,B0DLG43PH6,B0DLL479D1,B0DLLC56J9,B0DLNBB166,B0DLV8PRTS,B0DLVB14PR,B0DLVB39PN,B0DMVGSGVC,B0DMVL389Q,B0DN1DWLDQ,B0DN6WB8VW,B0DNQXWP8R,B0DPKXFS4S,B0DPWVMNXM,B0DQ96HKQC,B0DQKXVKGG,B0DQQCTLZR,B0DRV2BXFG,B0DSCMGCZT,B0DV5J2CHW,B0DVT4BYV4,B0DVT6RWLT,B0DW4FCWGT,B0DW4FCXMR,B0DWLVD4HN,B0DWX3R7FY,B0DXL2JLNB,B0F1WSSCXR,B0F1WWH7S8,B0F1WZMRXR,B0F1X42758,B0F1X4Y7WJ,B0F1X65JD7,B0F1X6BXB7,B0F1XBXX6P,B0F1XJJRVL,B0F2B2PQS2,B0F2B3R69Q,B0F2B59N5J,B0F2B5KFCM,B0F2B5PWVD,B0F2B86B2P,B0F2BZ2WH1,B0F2FBWXT8,B0F2FF6YQZ,B0F2FFV5KR,B0F2FJY1Z9,B0F2FQK471,B0F2FRV1GJ,B0F2G7W1YL,B0F2GBD4SJ,B0F34883LV,B0F4DP5FSY,B0F5M8F4N3,B0F5ZW8J7V,B0F61CBXYG,B0F6LTDN2Z,B0F7THY8YD,B0F8447T6S,B0F8448P38,B0F844G141,B0F845TBTF,B0F8476V2P,B0F847FR3D,B0F848K8VQ,B0FB61M8PH,B0FCJR2ZK4,B0FCZZNFRD,B0FD97CH35,B0FDKPQBSV,B0FGDRJGBV,B0FGVTBNK3,B0FGVVN1CR,B0FHKW1R4D,B0FJ52L24Z,B0FJ5Q4VMM,B0FJFXRLZ2,B0FJMDFV2Q,B0FJMFVC3C,B0FJMH7TBW,B0FJMHR1H3,B0FK7BLB59,B0FK7C7X9M,B0FKH8HB1Z,B0FKHPTJ8P,B0FM6YPD87,B0FNNGLJNN,B0FNX6SSYY,B0FP2249PC,B0FR54FRNX,B0FSSFZY63,B0FSSSJFR2,B0FSSWYLWW,B0FSSX8PSJ,B0FT2WXVZ2,B0FT2WZ5G7,B0FT2ZN4B1,B0FT351DQR,B0FT3VFV3T,B0FT3YJYDF,B0FT3YJYDJ,B0FT3Z1FJS,B0FT3Z8HQS,B0FT436VWP,B0FVCFDLWB,B0FVCGSB8J,B0FVCXNT7Z,B0FVF4TYJZ,B0FVFS3K3R,B0FVFSTCZQ,B0FVFV83WV,B0FVMMW19R,B0FVX8GB5G,B0FVX9TQRX,B0FVXCP1LS,B0FVXDYSZ3,B0FVXG2JG8,B0FVXG5DC9,B0FVXGLPST,B0FVXGNCPB,B0FVXGRSP3,B0FVXH6BM6,B0FVXHQMVW,B0FVXJQFLL,B0FW224X65,B0FW2CCSL4,B0FW2JBB5M,B0FW2JBB6Z,B0FW2RGQDR,B0FW2ZSCCJ,B0FW3P3RQ7,B0FW539CS2,B0FW545F2G,B0FW92T61G,B0FWD8VC7R,B0FWD9D4BQ,B0FWD9LQ59,B0FWD9T33N,B0FWVCJM2S,B0FWVM37PX,B0G1NDWFXB,B0G6DRYG1Q,B0G6DSS288,B0G6DZQGSD,B0G6F8TFXN,B0G6FLDM5T,B0G6FSRBP2,B0G6G35Y27,B0G8L4W3KQ,B0GCFVXH93,B0GCGSPYF1,B0GL8SD168,B0GL8ZYC74,B0GL926MNF,B0GL92SH29,B0GL95FRJW,B0GL9BJ7TT,B0GNMKX7R1,B0GNSJBNQM,B0GS9P33BN,B0GSYHSJTQ,B0GX6RTBHS,B0GX6S7851,B0GX6VG4YG,B0GXBS4VZS,B0GXRY2MXY,B0GXXR5L93,B0GZP6H2PH,B0H16F32DS,B0H1G48TPC,B0H2HTV3KY,B0H2JSQ9NB,B0H2SFKTY4,B0H3ST43Z8,B0H3SWHZX6,B0H4RRQHHX,B0H7NB94RS,B0H83D7HB1,B0H83P17PQ,B0H83PVNCP,B0H83R9NYN,B0HBNLP293,B0HBX8YCQ2,B0HBXLCNP2,B0HD7RYLYZ,B0HFB38CVT,B0HFK2TJWY,B0HK28ZCH9,B0HK5199PC,B0HLLBQGG9,B0HLLFFQ2J,B0HLLJ3Q2B,B0HLLJCDF2,B0HLPHW1T5,B0HLQ19DW7,B0HLQ37TL3,B0HLS6JFVW,B0HLXKNXF1,B0HLXPMBSB,B0HLZPQK97,B0HLZSW48P,B0HM1XWT9V,B0HMPMH2WR,B0HMXCW1Y9,B0HN8PFXT4,B0HN91R4CV,B0HNGZYFJ8,B0HPFQHKC3,B0HQ11P45X,B0HQ1J4273,B0HQ4MJ75Z,B0HQDDMZKP,B0HQDKKD55,B0HQDSLWX7,B0HR67VVQP,B0HRKHP2DH,B0HRKXKZTM,B0HRL3F552,B0HTR1TVX4').split(',').forEach(function (a) { KNOWN[a] = 1; });
  /*KNOWN:END*/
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

  function card(d) {
    var art = el('article', 'deal');
    art.setAttribute('data-asin', d.asin);
    var media = el('div', 'deal-media');
    var img = document.createElement('img');
    img.src = d.img;
    img.alt = d.title;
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
    body.appendChild(el('h3', 'deal-title live-title', d.title));
    body.appendChild(el('p', 'live-note', 'السعر والحالة على أمازون، وبيتغيروا في أي وقت.'));

    var a = document.createElement('a');
    a.className = 'btn btn-deal';
    if (KNOWN[d.asin]) {
      a.href = '/p/' + d.asin;
    } else {
      a.href = AMZ + d.asin + (TAG ? '?tag=' + TAG : '');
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
    return norm((d.title || '') + ' ' + (CAT_LABEL[d.cat] || '') + ' ' + (d.asin || ''));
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
    statusEl.textContent = first ? 'بنحمّل العروض…' : statusEl.textContent;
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
        if (first) {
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
  load(true);
  setInterval(function () { if (!document.hidden) load(false); }, REFRESH_MS);
})();
