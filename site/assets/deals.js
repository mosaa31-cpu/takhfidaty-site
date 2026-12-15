/* تخفيضاتي — العروض الحية
   بيجيب العروض من Worker الرصد (من غير أسعار) ويرسمها في الصفحة.
   العرض اللي يخلص بيختفي من الـJSON، فبيختفي من الصفحة في أول تحديث. */
(function () {
  'use strict';

  var API = 'https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json';
  var TAG = 'takhfidaty00-21';  // no valid Amazon.eg tag yet
  /*KNOWN:START*/
  var KNOWN = {};
  ('B0039UT5OU,B00INP0QRQ,B00KGTUDDE,B00WW75U36,B0114C7JQU,B0114E6PQI,B0114EAKD2,B018PPGH26,B01DEW66WQ,B01JIPHWNK,B06ZYSJPMQ,B072LQGD3G,B0743Y8LMV,B075L6BL61,B079D1VBYS,B07G4SRQY6,B07G9LQFJ8,B07QF2TVNK,B07S6NW55Y,B07S9S8NBK,B07SD191SK,B07SNSXNSX,B07V2JRQML,B07X6R3ZN5,B085XGHTRH,B086TSPJN7,B087DF5PC4,B089429W8S,B089Z71KXK,B08BJ17NM2,B08BV3DFYM,B08HVZB6JH,B08JM21JHN,B08KVW7D5N,B08L5W42HN,B08L8L52Q1,B08LNYTCL3,B08N5WP9NP,B08T713Y58,B08WJ6SCNX,B08WJN1SKB,B08WJNBM6G,B08WLBLMQL,B08WLCSL7B,B091CGGQHY,B091J7SFR4,B093FTF7LZ,B095CLQ1PT,B0968WWB88,B096929GC1,B096L529WR,B097F1CYRQ,B097KHGT4D,B099MR7MSV,B09BRHWM5C,B09DG9YK7G,B09F9T1B24,B09H6LZR7Y,B09KCMHQ53,B09L5JL3WM,B09MTGGJY7,B09NGHGRL9,B09QCJQX78,B09QYQDG5Q,B09VQMN2QC,B09W4DVHQK,B0B1L69CBP,B0B1ZV2VBJ,B0B221L46H,B0B28QLWB5,B0B3DPRH8G,B0B3F5G6RX,B0B49ZY1RS,B0B4KG93PC,B0B59SWP4F,B0B69G19YP,B0B6FV8RTB,B0B6MW8R7T,B0B74J1KYK,B0B74JWMQ6,B0B86LMYRH,B0B8NYK1YG,B0B9S7Q2WY,B0BCRTC5CR,B0BKG2LBJG,B0BLCKJNJB,B0BLCLD8Z5,B0BNWCY54Q,B0BNWDJZTZ,B0BNWDS6FL,B0BNWGNZN5,B0BPCL9L4H,B0BPR1P2LH,B0BPR2J38F,B0BPR34ZRR,B0BQGGQQJ6,B0BR3Z3XDJ,B0BTK1T8FK,B0BTK59Q22,B0BTKHR64R,B0BTTSDV45,B0BTY6TSFH,B0BW1KCL8N,B0BX98GX77,B0BXMSSR5Y,B0BXT2QXT4,B0BYT7W8GX,B0BZXT1RHW,B0C1RQN474,B0C2NHM3R5,B0C3312PMR,B0C3786HVM,B0C3WGKV7G,B0C4662B2M,B0C49Y4YXF,B0C629X3BW,B0C62HNBZK,B0C62J6J5H,B0C6B5Q9GR,B0C7WJVQN6,B0C7WLFRQX,B0C9MG1GT8,B0C9QT4145,B0C9STN22Q,B0CD7LQP1H,B0CFPHTMDX,B0CFVHVS1W,B0CHXHWYKH,B0CHXMN74N,B0CKJ8123N,B0CKJ8HWFX,B0CKJYSNHM,B0CKRZNN8D,B0CKS1CMRM,B0CKS1L8SB,B0CKS2T6PX,B0CKXY4FMR,B0CKY14JS4,B0CKZZV8BW,B0CL7GPTTB,B0CLKR5R4X,B0CLP35S4M,B0CMD3HK3H,B0CMD65JSF,B0CMTGFZ7C,B0CP855HDX,B0CPJRT22K,B0CQHDJ9XC,B0CQHPMPD8,B0CQTP1YK4,B0CQTP7HDH,B0CQVLR9J9,B0CR7H2MNT,B0CSG9ZYY2,B0CSXKW52W,B0CTVLX8GR,B0CTZPVC8Y,B0CVSH2XMM,B0CX8MT2M2,B0CXPTF753,B0CYQ5M6MQ,B0CYT7RVDV,B0CYTC6BQS,B0CZ94NRQW,B0CZLLL6ZD,B0CZLMYN8M,B0CZPNLTH5,B0D1CM6C47,B0D1FQPHYF,B0D2LX7D4Y,B0D2R3QZ71,B0D2R6C4HK,B0D2Y7Q61H,B0D2Y9ZBRS,B0D429542W,B0D4BQ33XH,B0D4DHXQSN,B0D54KYQ6Q,B0D5BNP2B7,B0D5CXZN8G,B0D5D6R5YK,B0D5D7D3SQ,B0D5HSQBV3,B0D5J3QPDG,B0D5WY3Y45,B0D69G81GN,B0D7J2SSL1,B0D7TDWZVN,B0D922WTZW,B0D94Q2VLQ,B0D9C5JRK9,B0DBGB526R,B0DBGFKQWN,B0DBLYMRMP,B0DC5DYDHL,B0DC5F7P3N,B0DC5FB9BF,B0DCGC5JS9,B0DCVRVWB7,B0DDKVXKVX,B0DDKZ48KH,B0DFGF6R1Y,B0DHGH1Y5R,B0DHGLZVSZ,B0DHSSNKHM,B0DHTYK36W,B0DHTZCJKP,B0DHXH1MDW,B0DHZRR3X8,B0DHZTK7BX,B0DHZV652D,B0DHZW7QTT,B0DHZWDG1S,B0DJ8ZPXX3,B0DJ97CLRD,B0DJ985ZLL,B0DJ9L7CDY,B0DJ9MS449,B0DJ9PTJXX,B0DJC3BBJL,B0DJHHTQ25,B0DK5F5HS8,B0DK5K92SS,B0DKP7JNNN,B0DL4P547D,B0DL6W4Y4F,B0DL6WYMCV,B0DL6ZMT16,B0DL7P31DM,B0DLLC56J9,B0DMVGSGVC,B0DMVJB8QB,B0DMVL389Q,B0DN1DWLDQ,B0DNQXWP8R,B0DPKXFS4S,B0DPXM2LN5,B0DQ96HKQC,B0DQKXVKGG,B0DRV2BXFG,B0DSLXWNVR,B0DSR1NQXT,B0DVT7ZCVG,B0DVT9H4NM,B0DVZNQJV1,B0DW4FCWGT,B0DW4FCXMR,B0DW4GWLYR,B0DWLVD4HN,B0DWX3R7FY,B0DXD78MZN,B0DZH8CGVQ,B0F1WSSCXR,B0F1WWH7S8,B0F1WWHJK2,B0F1WYZ3V3,B0F1X42758,B0F1X4Y7WJ,B0F1X65JD7,B0F1XBXX6P,B0F1XJJRVL,B0F1XK5PND,B0F1XK5V8Q,B0F2B2R52M,B0F2B2SL4J,B0F2B56991,B0F2B59N5J,B0F2B5KFCM,B0F2B6JXQL,B0F2B75H8T,B0F2F8VB9H,B0F2FBV3DY,B0F2FBWXT8,B0F2FF1T9Z,B0F2FFV5KR,B0F2FGZB2C,B0F2G3Q1PX,B0F2G6L5KP,B0F2G9B6LW,B0F34883LV,B0F34BH3CV,B0F4DP5FSY,B0F6LTDN2Z,B0F6VLJJBK,B0F7T9YKHP,B0F8437568,B0F8447T6S,B0F8448P38,B0F844G141,B0F845TBTF,B0FBB2X2V7,B0FBB4XT7M,B0FD97CH35,B0FDKPQBSV,B0FG3HR7D1,B0FGDRJGBV,B0FGVVN1CR,B0FH7231T5,B0FHKW1R4D,B0FJFXRLZ2,B0FJMDFV2Q,B0FJMH7TBW,B0FK7BLB59,B0FK7SLNZ2,B0FKB5TG3W,B0FKHPTJ8P,B0FKZMJZVD,B0FLQT9CWW,B0FM6YPD87,B0FMKCP93K,B0FNNGLJNN,B0FNPN7JYR,B0FNX6SSYY,B0FP1TW76D,B0FP2249PC,B0FPR915JQ,B0FPYK6WB6,B0FR54FRNX,B0FSSN87KZ,B0FSSZP9VP,B0FT2WXVZ2,B0FT3VFV3T,B0FT3Y4J3J,B0FT3YJYDJ,B0FT3Z1FJS,B0FT3Z25YT,B0FT41RGGN,B0FT41VT7M,B0FT4353PY,B0FTZ6GZV3,B0FV9519RT,B0FVC7NPZP,B0FVCGSB8J,B0FVCJVFLT,B0FVCNS5WF,B0FVCWBDTG,B0FVCZ1N7M,B0FVF4TYJZ,B0FVFS3K3R,B0FVFSGCP2,B0FVFSTCZQ,B0FVFV83WV,B0FVMMW19R,B0FVX9LS7T,B0FVXCP1LS,B0FVXGNCPB,B0FVXGQ81P,B0FVXHBWNB,B0FVXHGNPR,B0FW2JBB6Z,B0FW2RGQDR,B0FW2ZSCCJ,B0FW3MKCM4,B0FW3N6DPD,B0FW3P3RQ7,B0FW545F2G,B0FW54R4Z1,B0FW7VJK58,B0FW93QSRQ,B0FWBRQ3TP,B0FWD7JL3P,B0FWD9YNLK,B0FWDF864F,B0FWSF58M2,B0G2LMMLRD,B0G6DRYG1Q,B0G6DZQGSD,B0G6F8TFXN,B0G6FLDM5T,B0G6FSRBP2,B0G6G35Y27,B0GCFW1MLF,B0GCHPVRPM,B0GDGYH1BM,B0GJRLV3WT,B0GL8SD168,B0GL8ZYC74,B0GL926MNF,B0GL92SH29,B0GL95FRJW,B0GL9BJ7TT,B0GNMKX7R1,B0GPLKHRLB,B0GS9VD53F,B0GSYHSJTQ,B0GTWR67PV,B0GX6S7851,B0GXXR5L93,B0GZP6H2PH,B0GZPMYJP7,B0H16F32DS,B0H1G48TPC,B0H2HTV3KY,B0H2HYVPTY,B0H2JSQ9NB,B0H2SFKTY4,B0H3SRBH4N,B0H3ST43Z8,B0H3SWHZX6,B0H3T5ZN9M,B0H3T6VFD7,B0H3T7MJ2G,B0H6C8F9ZV,B0H7NB94RS,B0H83D7HB1,B0H83P17PQ,B0H83PVNCP,B0HBX8YCQ2,B0HBXLCNP2,B0HFB38CVT,B0HFK2TJWY,B0HFPPFRRK,B0HLPHW1T5,B0HLPLTF93,B0HLPNZ2ZG,B0HLPVPW4L,B0HLQ19DW7,B0HLQ37TL3,B0HLXKNXF1,B0HLZLLH1V,B0HLZPQK97,B0HLZSW48P,B0HMPMH2WR,B0HMXCW1Y9,B0HN8PFXT4,B0HN91R4CV,B0HP6MWFBW,B0HP85QQY1,B0HP86RNXD,B0HPZWD767,B0HPZZ5PXN,B0HQ49BV7V,B0HR67VVQP,B0HRHCC9FW,B0HRHTDGB3').split(',').forEach(function (a) { KNOWN[a] = 1; });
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

  function haystack(d) {
    return ((d.title || '') + ' ' + (CAT_LABEL[d.cat] || '') + ' ' + (d.asin || '')).toLowerCase();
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
    var needle = q.trim().toLowerCase();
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
