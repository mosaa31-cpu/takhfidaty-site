/* تخفيضاتي — العروض الحية
   بيجيب العروض من Worker الرصد (من غير أسعار) ويرسمها في الصفحة.
   العرض اللي يخلص بيختفي من الـJSON، فبيختفي من الصفحة في أول تحديث. */
(function () {
  'use strict';

  var API = 'https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json';
  var TAG = 'takhfidaty-21';
  /*KNOWN:START*/
  var KNOWN = {};
  ('B000MWV7T4,B000MXIMZ0,B002AQRT2E,B002NGV6NO,B004SI1QNU,B005A417K8,B00EOUBX4E,B00VG9ZQ6M,B01J4QHNHI,B01LI4HJYG,B01MUCLYY0,B06XS9VSXR,B072LQGD3G,B07333LBB7,B073K4SQHF,B076DGY1NS,B079MLKJV5,B07BWF4L23,B07BXRJJFJ,B07C26VDHC,B07C29G74F,B07CTHCV39,B07D492HSS,B07FQ5Y8SW,B07GX59RDL,B07GXQF76F,B07GZY6H2N,B07HNXWDZG,B07PCM12QY,B07QNH3VX1,B07S34V3D2,B07S6CKS37,B07SNSXNSX,B07TQZCK24,B07Z1W4N1N,B081F9L3LL,B081FBDKDD,B085XGHTRH,B087DBL6V9,B088HGY89N,B08CB4H4V6,B08CCSR8JJ,B08CCT4S21,B08D8D6HQ1,B08H17MN6W,B08HVZB6JH,B08HW11ZG8,B08LNYTCL3,B08LNZCL5P,B08N5WP9NP,B08WJJK4H1,B08WJMSZVV,B08WJNBM6G,B08X19975G,B08XBXCL3N,B091BN81N3,B091CNY5QW,B091J7SFR4,B091J9M6L7,B091JBJ73B,B09321TRQ7,B093FTF7LZ,B093TY15ZT,B095CLQ1PT,B095H9ZLWQ,B095HBTMVN,B0968WWB88,B096L529WR,B096W252JR,B0971HSCC4,B097DHHRHZ,B097F1CYRQ,B098QGN1ZB,B09FPNBMHH,B09JZHKLW9,B09M6X9CGX,B09N9PYZD3,B09NGHGRL9,B09PFBNSBQ,B09RB95G1T,B09SQ21VHK,B09T37VCPL,B09VQMN2QC,B09X6ZN9HQ,B09XQSP1TB,B09YBDX2BT,B09YVGR8FF,B0B4XSBJDP,B0B69G19YP,B0B6MW8R7T,B0B8ZS8T8C,B0B9C8MJ2B,B0BCRTC5CR,B0BF5CLXFV,B0BGCY9NQY,B0BGSZZ8Y7,B0BHRHR1GR,B0BJ4F2NGX,B0BK99VMHY,B0BLCK8171,B0BNWC73VY,B0BNWD62TN,B0BNWF7V7M,B0BQM5MMSB,B0BTFCTVVS,B0BTTQ2J5T,B0BVRLBS9J,B0BXLR74RR,B0BXLRRFG5,B0BZX9S2BP,B0C1C13K9Q,B0C1DY6WNR,B0C34NB85J,B0C34RNQ3F,B0C3514BQ8,B0C3786HVM,B0C629X3BW,B0C62FTWPQ,B0C62HL34T,B0C62HNBZK,B0C9QXPHNQ,B0C9QXV5W5,B0C9QY2LRM,B0C9QY52PF,B0C9R13M93,B0CC9MD7FN,B0CD839BLQ,B0CFWP3QMW,B0CFWS1Z1T,B0CG2CZT21,B0CG5FVBSF,B0CGMPW7CP,B0CH5HC8G5,B0CHXH5X8J,B0CHXHWYKH,B0CJFQM4RK,B0CJSXNPWR,B0CJSZWW3W,B0CJT1PH1F,B0CJT2RX1K,B0CJYKWY4D,B0CK2R9GJH,B0CKJMQ3XG,B0CKJS4W8L,B0CKWGFT7X,B0CKWJ8XJ7,B0CKXSMS8D,B0CKXW5W1T,B0CL2T7CND,B0CMD3HK3H,B0CMD3XTJX,B0CMDK9FWG,B0CN1J2BZS,B0CN3VL6T2,B0CN9JNF3V,B0CNH6ZSN4,B0CP872YDK,B0CPC8TF59,B0CPJG9W68,B0CPJRT22K,B0CPJS16WB,B0CPJSR6KK,B0CTRS2P4Y,B0CTRWH1RM,B0CVXFZQ1R,B0CVZS25MR,B0CVZZ5WTB,B0CXJCBPMC,B0CYPZPJC4,B0CYTCLP61,B0CYTCMT3J,B0CYTGQ343,B0CYV8WSK5,B0CYVD4JQ4,B0CYVGXHQH,B0CZ12CV3L,B0CZ6NMHX9,B0CZ89429Y,B0CZ91W3MX,B0CZPNLTH5,B0CZPNR7NJ,B0CZPNTV5Q,B0CZPP4WRT,B0CZPPGYXQ,B0CZPQLFNS,B0CZPQZJFY,B0CZS76J88,B0CZV29CS8,B0D19M13TK,B0D1CQ17XH,B0D1J3MN87,B0D1J6PDRP,B0D1NN1HFR,B0D2LX7D4Y,B0D2R234DC,B0D31YN3H3,B0D3XZSZVH,B0D3YY2DCK,B0D3Z2BJST,B0D42DCFNH,B0D54FP8L1,B0D5BPYRR2,B0D5D83P6T,B0D5SHRGLT,B0D68TT3ZJ,B0D7J2SSL1,B0D7TDWZVN,B0D9KFCTV1,B0D9KJR8G3,B0DB2ZDXF5,B0DBM18K6D,B0DC5F7P3N,B0DCVRVWB7,B0DD87JP11,B0DDKWS9K3,B0DFGF6R1Y,B0DH533TSS,B0DHGGGD24,B0DHSL17BN,B0DHVV5G1C,B0DHX7T237,B0DHX89J2W,B0DHX95GHR,B0DHXDF26H,B0DHZRR3X8,B0DHZSVHDJ,B0DHZT94P4,B0DJ8Z4VSN,B0DJDGQ14W,B0DJHHTQ25,B0DJLTN5W4,B0DKP7JNNN,B0DL4NG514,B0DL4NNY13,B0DL4P547D,B0DL6P8MMZ,B0DL6VWFNZ,B0DL6W4Y4F,B0DL6ZMT16,B0DL77X788,B0DLHZXH7M,B0DLLC56J9,B0DLVCQTT5,B0DMVHBWH9,B0DMVJ8BZY,B0DMVKJGMM,B0DNQXWP8R,B0DNX2MRHF,B0DP5JVCKG,B0DPKXFS4S,B0DQ8N99DT,B0DQ8NBK5N,B0DQ8NC6LD,B0DQ8Z16JW,B0DQ932YVM,B0DQ96HKQC,B0DRV2BXFG,B0DT4DR3MC,B0DV1Y43RK,B0DVT4BYV4,B0DVT4DVFM,B0DVT665NH,B0DVT69X7R,B0DVT72WY9,B0DVT9GHMH,B0DW6285BT,B0DWLVD4HN,B0DY6PG6YX,B0DZLNN23F,B0F1WSSNC4,B0F1WYWPJR,B0F1WZ8L2C,B0F1WZZJF8,B0F1X2YWVV,B0F1X92Y4J,B0F1XFQGX2,B0F1XGS2J1,B0F1XJ4TY7,B0F1XJHQF6,B0F1XK5WZQ,B0F2B2JP7L,B0F2B2PQS2,B0F2B3R69Q,B0F2B59N5J,B0F2B68YLS,B0F2B69ZWK,B0F2B76BYD,B0F2B76VX8,B0F2B7C6Z8,B0F2FBQ6KD,B0F2FQCH5S,B0F2FQRYQM,B0F2FTSQR5,B0F335QDDW,B0F3CYDH2F,B0F6LTDN2Z,B0F99P55PV,B0F9WRKPJY,B0FBS8QLBB,B0FBX8MM6Q,B0FFQ7CQH1,B0FGVTJS64,B0FH7231T5,B0FJ591PZM,B0FJFXRLZ2,B0FJMFJL8B,B0FJMG9WWF,B0FJMJP2ZM,B0FK2LM14B,B0FK2MCRFC,B0FK4GRDD3,B0FK6CKRN7,B0FK6RJRB9,B0FK6Z4G1M,B0FLQQGG1X,B0FM6YPD87,B0FP2249PC,B0FSSPGDFY,B0FSSS6QFL,B0FSSYGJ1K,B0FSSZP9VP,B0FT2WV8SL,B0FT2WZ5G7,B0FT2X194P,B0FT388V33,B0FT3P8M9P,B0FT3W9LGL,B0FT3XT286,B0FT3Y4J3J,B0FT3YSSTV,B0FT3Z89MS,B0FT3ZFRMQ,B0FT413BVN,B0FT41PXTR,B0FT41QJYF,B0FT41RGGN,B0FT41VT7M,B0FT4287HH,B0FT42D5YC,B0FT42WPSF,B0FT434JJF,B0FT43Y8HN,B0FT46MYJX,B0FTZ6GZV3,B0FVCFDLWB,B0FVCG7GXS,B0FVCGSB8J,B0FVCJG3MN,B0FVCL3GST,B0FVCVVSTD,B0FVCZJR3K,B0FVD2NJJ4,B0FVD4HQ56,B0FVD6QSJW,B0FVDV8FGM,B0FVF4TYJZ,B0FVF8PC6L,B0FVFTJ5ZP,B0FVFWBXST,B0FVH7Z2DF,B0FVX8GB5G,B0FVX9TQRX,B0FVXF9C5S,B0FVXFYKKL,B0FVXG5DC9,B0FVXGNCPB,B0FVXGQ81P,B0FVXGZ89Q,B0FVXH6BM6,B0FW291X3T,B0FW2PNGG5,B0FW2RGQDR,B0FW2ZSCCJ,B0FW35Z8YY,B0FW3Y6GV8,B0FW5235D9,B0FW54KYZK,B0FW55DKMM,B0FW56JXB9,B0FW75W3X1,B0FW7B5C84,B0FW7K3ZJ9,B0FW7VC98Z,B0FW7Y2CB1,B0FW8V22PC,B0FW8YBTKP,B0FW9RPBGL,B0FWD78V7Y,B0FWD83BJF,B0FWD8ZS35,B0FWD95MXN,B0FX3BHP9Q,B0FY3HYVRB,B0FY3JM5RL,B0FY6XZTDR,B0FYJM768S,B0G264WR9T,B0G42LSRS8,B0G4WJH4QV,B0G5QTD7HN,B0G6DSS288,B0G6DY5VVG,B0G6DZQGSD,B0G6DZT4Y3,B0G6FBNJZY,B0G6FD5FDX,B0G6FH8K1Y,B0G6FLNTFZ,B0G6FP6TYY,B0G6FW4434,B0G6FWCHVS,B0G6FWD8N7,B0GCFWPPT7,B0GCG872P4,B0GCJHR9FQ,B0GDXY6HWH,B0GGHY3TLL,B0GK9H82DT,B0GKHL814K,B0GNSJBNQM,B0GQZ5Z4KV,B0GS9R4R22,B0GS9ZHBMW,B0GVTZK5Q9,B0GWMX91G9,B0GYPTLN1W,B0H29G89V7,B0H31JPY9Q,B0H3PB7GG4,B0H4W73QY5,B0H4W749SL,B0H5KJBQTS,B0H83D7HB1,B0H83GNPC6,B0H83PVNCP,B0H9Z5TYXS,B0HDV1JCCK,B0HFG3YL9L,B0HFRY7G5Q,B0HG7L4S9J,B0HGBMX1DT,B0HHFCNZ3G,B0HJSZPP13,B0HK28ZCH9,B0HK4FJPH4,B0HK51NB55,B0HKSNCRN4,B0HKT2RQ3M,B0HKT4LW4D,B0HKT6DV69,B0HLPHW1T5,B0HLPPFKJJ,B0HLPRT6QM,B0HLPV4VJC,B0HLPXRWZX,B0HLPY7T9Y,B0HLPYYJQ3,B0HLQCBZLC,B0HLZJ8P1K,B0HLZLHVSK,B0HLZSW48P,B0HLZXGNWZ,B0HLZXNZCG,B0HM15R17Z,B0HM6LLN3J,B0HMPNS5JC,B0HMXCW1Y9,B0HMXGJPDP,B0HNGN4SZF,B0HNXRWSZG,B0HNY6K58B,B0HP8DTZD4,B0HPC6WWVW,B0HPC8QTCS,B0HPCC1WJS,B0HPD1HLPK,B0HQ13ZR8F,B0HQ4BYH44,B0HQ4C6X1P,B0HQ4LSVSR,B0HQ4MJ75Z,B0HQ51X5HX,B0HQD4RHDF,B0HQD5D8L5,B0HQD75B6N,B0HQDLWXNN,B0HQJRK35L,B0HQJWCLV5,B0HR62GH1S,B0HR67PN6B,B0HR6H9SF8,B0HRKHP2DH,B0HRKTVSFD').split(',').forEach(function (a) { KNOWN[a] = 1; });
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
      a.href = AMZ + d.asin + '?tag=' + TAG;
      a.target = '_blank';
      a.rel = 'nofollow sponsored noopener';
    }
    a.textContent = 'شوف السعر على أمازون';
    body.appendChild(a);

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
    fetch(API, { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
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
