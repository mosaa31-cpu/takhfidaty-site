/* تخفيضاتي — العروض الحية
   بيجيب العروض من Worker الرصد (من غير أسعار) ويرسمها في الصفحة.
   العرض اللي يخلص بيختفي من الـJSON، فبيختفي من الصفحة في أول تحديث. */
(function () {
  'use strict';


  var API = 'https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json';
  var TAG = 'takhfidaty00-21';  // no valid Amazon.eg tag yet
  /*KNOWN:START*/
  var KNOWN = {};
  ('B000G2AWDC,B0019UQDCE,B0039UT5OU,B005A417K8,B0114C1W40,B0114C3GDA,B0114C7JQU,B0114E6PQI,B0114EAKD2,B017MGF0CW,B017MGI0SS,B01ACRGV8K,B01KC1032G,B075L6BL61,B078H2FRYL,B078WNJ45J,B0791LDS75,B07D2HQFJQ,B07DP1TF93,B07FZPPXHQ,B07GV52BNH,B07HRNVZ5Y,B07KRG7P7G,B07LBGZC99,B07LBS2S8J,B07S247GVH,B07S36DPFC,B07S374BM8,B07SNSXNSX,B07WDJXS2H,B07XKV2QPC,B07Y8JTWT3,B0851PPGNG,B0851PZYCS,B0851QDXHM,B086M12GN8,B086M1CL4V,B089T92G5J,B08CCSS2GB,B08DF7WV9M,B08HVZB6JH,B08KVW7D5N,B08N5WP9NP,B08P99Z9SV,B08QW48JSB,B08QW4HSWD,B08QW5JBVJ,B08QW5RG17,B08T713Y58,B08WJJK4H1,B08WJJMWBP,B08WJN1SKB,B08WJNBM6G,B08WJNNBT1,B08WLBLMQL,B08YY1WQRQ,B08Z7G4BJ2,B091CGGQHY,B09321TRQ7,B093G63PNG,B095CLQ1PT,B095H9ZLWQ,B097BHGXLZ,B099MR7MSV,B09DG9YK7G,B09H6LZR7Y,B09JSQKGXK,B09P5FQBRC,B09SQ21VHK,B0B1YZKM3N,B0B3DPRH8G,B0B3RVZ2SC,B0B4KG93PC,B0B4WZ64LZ,B0B6TV2CMF,B0B74J1KYK,B0B74JWMQ6,B0B86LMYRH,B0B8NYK1YG,B0B9S7Q2WY,B0BC75VYB2,B0BLCLSTCN,B0BLJ34LNB,B0BMWGCJSG,B0BMWHLFJT,B0BNWDB57Z,B0BPCL9L4H,B0BQMJYRXZ,B0BR3Z3XDJ,B0BRXSSJNJ,B0BS1K37D1,B0BTFCTVVS,B0BTK1T8FK,B0BTKBRSL8,B0BTKHR64R,B0BW1KCL8N,B0BW1TKGNR,B0BW1V6KDJ,B0BXB2CNQ3,B0BYT7W8GX,B0C16WF41R,B0C1CL4WKJ,B0C2QN3ST9,B0C34R8QMQ,B0C3786HVM,B0C3WF7KJY,B0C3WGGGS7,B0C4PFX3HJ,B0C62CPTCR,B0C62FBB1N,B0C62HNBZK,B0C6CCM8BS,B0C8JTLZLR,B0C9QY4ZX7,B0CB9GFD6R,B0CFPHTMDX,B0CFQTJS77,B0CFRHXDD3,B0CFYSF4B5,B0CG5FVBSF,B0CHGK61FP,B0CJJKD6XG,B0CJSY5GYH,B0CKJ4M5YV,B0CKJ83V8K,B0CKQZJVCK,B0CKRZPTQC,B0CKTS4YB1,B0CKXXRR4P,B0CKXY4FMR,B0CKXZB4BH,B0CL7GPTTB,B0CLDKYB3T,B0CM39QLXY,B0CMM89Y6Z,B0CMX6J6V8,B0CNH6ZSN4,B0CP7NV936,B0CQ2VH7NP,B0CQ324CC7,B0CQHPMPD8,B0CQTNBTDX,B0CR9FP6YC,B0CRQ59X4K,B0CSDW7WP4,B0CTKFNLL9,B0CTMSQGSL,B0CTRS2P4Y,B0CTZPVC8Y,B0CWMQ3DW4,B0CX8MT2M2,B0CX92BCZQ,B0CXJJK2G2,B0CYTBLD3L,B0CYTCQ7T5,B0CYTFB73V,B0CZ8CM9Q4,B0CZ93TF93,B0CZP7BPTV,B0CZPC5Q53,B0CZPCB414,B0CZS4XSHJ,B0CZS76J88,B0D1FQPHYF,B0D2LX7D4Y,B0D2R93RLS,B0D3XNZBWQ,B0D3XRMGNQ,B0D3YZWBPZ,B0D3Z3SPKM,B0D54GSJB7,B0D54LD1X6,B0D5BR7KQ1,B0D69G81GN,B0D69KZX2L,B0D6VYC5VK,B0D7TDWZVN,B0D854LQLS,B0D9PP29TJ,B0DBG9C9KF,B0DBGCZJX4,B0DBLYMRMP,B0DBM18K6D,B0DC5DYDHL,B0DC5F7P3N,B0DC5FB9BF,B0DF2VFBFP,B0DG5BJNRK,B0DG6G915N,B0DH8KZ7QW,B0DHGGM5NS,B0DHGRZYJ8,B0DHSSNKHM,B0DHXDCYDJ,B0DHZRR3X8,B0DHZSY6LZ,B0DJ7C1GSW,B0DJ9MX9RC,B0DJ9NQQ2Y,B0DJDFHDZ9,B0DJDFY1YB,B0DJDGMDTR,B0DJDGYKFD,B0DJHHTQ25,B0DKG98XKP,B0DL4NL2JN,B0DL6W4Y4F,B0DL79GY4Y,B0DL7MRK1K,B0DL7QJKTZ,B0DLFXQ3BD,B0DMVJ8BZY,B0DMVJB2V3,B0DMVKJGMM,B0DN9GD564,B0DN9P8K2W,B0DNG7LCRW,B0DNX2MRHF,B0DQ8NBK5N,B0DQ92GTXZ,B0DQKXVKGG,B0DR7CH2KV,B0DRV2BXFG,B0DVBCQN3J,B0DVT4DVFM,B0DVT6WWQ1,B0DVT7FLJ1,B0DVT9GHMH,B0DVZMWYMM,B0DVZR13XF,B0DW4FCWGT,B0DW4FCXMR,B0DWLVD4HN,B0F1WWH7S8,B0F1WWHJK2,B0F1WWKMTK,B0F1WZXCWZ,B0F1X5SV5J,B0F1X7TCL5,B0F1XBFVBR,B0F225NQS2,B0F2B2SL4J,B0F2B59JK5,B0F2B5SJWB,B0F2C7TZMJ,B0F2F99G89,B0F2FBT4KN,B0F2FD16RY,B0F2FJY1Z9,B0F2FPW76Y,B0F2FWVJ1H,B0F2G44G93,B0F337L92G,B0F3387J16,B0F347F1B5,B0F3CL22FY,B0F4DP5FSY,B0F5QRS2MM,B0F6LTDN2Z,B0F847J1XL,B0F88DB4FQ,B0F88F62TC,B0F8N6P54Q,B0F8QV2MJ8,B0F9ZYQR3K,B0FB1JJH4H,B0FB3XKWHD,B0FBMFJJ44,B0FBSD58B9,B0FCHN6X98,B0FCZZNFRD,B0FD9Q8C7R,B0FDKPQBSV,B0FFLBLCYL,B0FGVWFHPX,B0FH3843SL,B0FH6X6Z3T,B0FJL2C4RF,B0FJMC76CL,B0FJMHBKV3,B0FJMHD6WL,B0FJMHYRPH,B0FK44KGPQ,B0FK6CC71N,B0FK6N11ZX,B0FK6QRLMN,B0FKBWS861,B0FKHFCPB5,B0FKHPTJ8P,B0FKJ7SFY4,B0FM6YPD87,B0FNX6SSYY,B0FP1WPMBW,B0FPQQGND1,B0FSHQTM51,B0FSS4MDXG,B0FSSS6QFL,B0FST5VXS7,B0FT2WT32G,B0FT2WT8XY,B0FT2WTJ9G,B0FT2WZ5G7,B0FT2ZN4B1,B0FT3397MC,B0FT364Q67,B0FT368GB8,B0FT37RZKY,B0FT3P8WHF,B0FT3P8WLY,B0FT3P9XZ3,B0FT3PB33K,B0FT3VFV3T,B0FT3VLJW5,B0FT3VLJWW,B0FT3XYB7L,B0FT3YJYDF,B0FT3YW87H,B0FT3Z1FJS,B0FT3Z1HKV,B0FT41VT7M,B0FT42D5YC,B0FT42QZTG,B0FT43Y8HN,B0FT443F8N,B0FT44LQYV,B0FT4G323X,B0FTG2X1RN,B0FTG63MPJ,B0FV9519RT,B0FVC9KRKD,B0FVC9M8SP,B0FVCFYTT8,B0FVCGTYH4,B0FVCWBDTG,B0FVCWHSLB,B0FVF1S7DJ,B0FVF4TYJZ,B0FVF5WSWC,B0FVFT5D7T,B0FVFV83WV,B0FVX9LS7T,B0FVX9TQRX,B0FVXFXDL6,B0FVXG5DC9,B0FVXGLPST,B0FVXGNCPB,B0FW224X65,B0FW25YF5R,B0FW2RGQDR,B0FW2ZSCCJ,B0FW31KV9V,B0FW35Z8YY,B0FW3P3RQ7,B0FW3WJYP4,B0FW514CYC,B0FW53ZGQ5,B0FW6STWKF,B0FW7B675X,B0FW7VJK58,B0FW7Y2CB1,B0FW8WGSYL,B0FW9BPMHK,B0FWD7JL3P,B0FWD88KJJ,B0FWD88WXC,B0FWD9LQ59,B0FWDBDZ3H,B0FWDC244M,B0FWDC8Y4V,B0FWDDQ153,B0FWG5JH4K,B0FWVCJM2S,B0FXBJDMHK,B0FXH3K7CX,B0FXYVFD5J,B0FY3JM5RL,B0G3N7DPQP,B0G4WJVHKB,B0G53L24DF,B0G5J6M5ZT,B0G5QZ1P8M,B0G6DQ57QT,B0G6DZ9KD9,B0G6F8BS3G,B0G6FJQVHB,B0G6FMRVGH,B0G6FR49DM,B0GCH26V8S,B0GJSQ3C6C,B0GJSWQHYS,B0GL8N9VKD,B0GL8Q1P3G,B0GL8TB3ZZ,B0GL8TLB59,B0GL8TW94W,B0GL8Z7XPG,B0GL8ZPPJ3,B0GL911VX2,B0GL91NRTM,B0GL95KKMY,B0GL9BJ7TT,B0GM3RBQRQ,B0GNMKX7R1,B0GNN3TG8M,B0GSKSC9FH,B0GW5Q93ZL,B0GWF2PC75,B0GWF81BW2,B0GX7455NK,B0GX79PD62,B0GXXR5L93,B0GY96Q6HJ,B0GYP9K7GJ,B0GYPHYL3T,B0GYYX9YQP,B0GZ4HHQQF,B0H29G89V7,B0H2HSF7VV,B0H2HV35NT,B0H2HWZ94V,B0H2HY1C19,B0H2HYK881,B0H2HZ8RDC,B0H2JSQ9NB,B0H2SFKTY4,B0H31C511W,B0H3MDPJJN,B0H3T4RVSZ,B0H41LXBGQ,B0H55C41SH,B0H55C53R1,B0H55D9XGG,B0H55JK6N2,B0H73CFW83,B0H83F8HFD,B0H83GNPC6,B0H83NB45Z,B0H8SM29M8,B0H9FYXVZ5,B0HBNLP293,B0HBX8YCQ2,B0HBXLCNP2,B0HDX4BJCQ,B0HF6KYM3C,B0HFB38CVT,B0HFG1N34G,B0HFG39F9Y,B0HFG8PRF3,B0HFGCGKHR,B0HFGGRHGV,B0HFGHKGYL,B0HFK2TJWY,B0HHDYSVYV,B0HHFHYKL7,B0HJ3T791Y,B0HJZDV1KF,B0HK1FLZDL,B0HKJPJH5S,B0HKK255YX,B0HKSSPP73,B0HKT2WW47,B0HLLBQGG9,B0HLLFFPZ4,B0HLLJ3Q2B,B0HLPRP7CR,B0HLQ3PHMS,B0HLWDS8FK,B0HLZLLH1V,B0HLZPQK97,B0HLZQWJ3B,B0HLZS3VVN,B0HLZS9T13,B0HMXCW1Y9,B0HN53FJ5G,B0HN5KXTVX,B0HNHBLJRT,B0HPC8Z5VW,B0HPYCJ5K7,B0HQ169QDM,B0HQ1BWTKR,B0HQ1CL7DZ,B0HQ1G4DXP,B0HQ48WK6Y,B0HQ49L4TH,B0HQ4HQ1ZH,B0HQ4HXKJK,B0HQD5Z9Y9,B0HQDGFCR5,B0HQDHVPWT,B0HQDLWXNN,B0HQDP5B4D,B0HQDQT2FT,B0HQF5L9CK,B0HQF966J3,B0HQFBZ587,B0HQWRBXLY,B0HQWT9214,B0HQWTWVNV,B0HQXFCJDF,B0HR6GQG8P,B0HRV4XMH7,B0HRV83VYN').split(',').forEach(function (a) { KNOWN[a] = 1; });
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
    img.alt = decodeEnt(d.title);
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
    body.appendChild(el('h2', 'deal-title live-title', decodeEnt(d.title)));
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
  load(true);
  setInterval(function () { if (!document.hidden) load(false); }, REFRESH_MS);
})();
