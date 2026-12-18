/* تخفيضاتي — العروض الحية
   بيجيب العروض من Worker الرصد (من غير أسعار) ويرسمها في الصفحة.
   العرض اللي يخلص بيختفي من الـJSON، فبيختفي من الصفحة في أول تحديث. */
(function () {
  'use strict';


  var API = 'https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json';
  var TAG = 'takhfidaty00-21';  // no valid Amazon.eg tag yet
  /*KNOWN:START*/
  var KNOWN = {};
  ('B000G24LZM,B0019UQDCE,B0039UT5OU,B005DDYPW8,B00O7T0EUG,B0114C1W40,B0114C3GDA,B0114C7JQU,B0114E6PQI,B0114EAKD2,B01ACRGV8K,B01BNA1C48,B01KC1032G,B01N2TBPRF,B01NBU9R3F,B071Y3MB31,B075L6BL61,B078H2FRYL,B07BG1DMJL,B07D7HD7WR,B07DP1TF93,B07FZPPXHQ,B07GV52BNH,B07KRG7P7G,B07LBS2S8J,B07MMN4DH5,B07PKX6PZK,B07S247GVH,B07S36DPFC,B07SNSXNSX,B07V8H7QPF,B07VJHN1SF,B07VSC8MJ1,B07XKV2QPC,B07YVT9K2R,B083FQVVRG,B089T92G5J,B08D6SRX67,B08HVZB6JH,B08KVW7D5N,B08N5WP9NP,B08P99Z9SV,B08QW48JSB,B08QW5JBVJ,B08T713Y58,B08WJJMWBP,B08WJN1SKB,B08WJNBM6G,B08WJNNBT1,B08WJQ45WP,B08WLBLMQL,B08YRVTWW6,B08YY1WQRQ,B091CGGQHY,B091P14JZZ,B0922LKQGR,B093G63PNG,B093QL5VZJ,B093TX5X31,B095CLQ1PT,B095H9ZLWQ,B0964FB39D,B099MR7MSV,B09DG9YK7G,B09H3MZZK7,B09H6LZR7Y,B09JSQKGXK,B09SQ21VHK,B09SQWQ4TC,B09T37VCPL,B09ZDSLKCS,B0B3DPRH8G,B0B3RVZ2SC,B0B4WZ64LZ,B0B6TV2CMF,B0B86LMYRH,B0B8NYK1YG,B0B8ZRV8W2,B0B9LF7SL3,B0B9S7Q2WY,B0BC75VYB2,B0BGD653JM,B0BGVM7GG7,B0BJL32BKW,B0BMWGCJSG,B0BMWHLFJT,B0BNND6KNL,B0BNWC73VY,B0BNWCY54Q,B0BNWDB57Z,B0BPCL9L4H,B0BQMJYRXZ,B0BR3Z3XDJ,B0BS1K37D1,B0BSNTRPCN,B0BT9TMSS2,B0BTK59Q22,B0BTKHR64R,B0BW1KCL8N,B0BW1TKGNR,B0BW1V6KDJ,B0BX98GX77,B0BX98PXK2,B0BX99Z7D4,B0BXB2CNQ3,B0BYT7W8GX,B0C1CL4WKJ,B0C34R8QMQ,B0C34RNQ3F,B0C3786HVM,B0C3W7X78N,B0C3WF7KJY,B0C3WG2K5X,B0C3WGGGS7,B0C629X3BW,B0C62FBB1N,B0C62HNBZK,B0C81LR5P6,B0C9QT4145,B0C9QY4ZX7,B0CD7MLNG1,B0CDMHS61S,B0CDQMBN9X,B0CFPHTMDX,B0CFRHXDD3,B0CFWS1Z1T,B0CHF7YZBK,B0CHGK61FP,B0CHXHWYKH,B0CHXJNZBS,B0CJJKD6XG,B0CJTZT3Q8,B0CJV59FMC,B0CKJ4M5YV,B0CKQZJVCK,B0CKTS4YB1,B0CKXTQWC6,B0CKXY4FMR,B0CKXYG6BN,B0CKXYQ2V5,B0CKXZB4BH,B0CL7GPTTB,B0CM39QLXY,B0CMX6J6V8,B0CNT5T94S,B0CP7NV936,B0CPDKT3YL,B0CPDL25XW,B0CQ2VH7NP,B0CQ2X9XLW,B0CQHPMPD8,B0CQTNBTDX,B0CSDW7WP4,B0CTKFNLL9,B0CTMTTN37,B0CTRS2P4Y,B0CTZPVC8Y,B0CWMQ3DW4,B0CX8MT2M2,B0CX92BCZQ,B0CXJJK2G2,B0CYPYXX2K,B0CYQ2G495,B0CYTBLD3L,B0CYTG5VFL,B0CZLMYN8M,B0CZP7BPTV,B0CZP9D1G6,B0CZS5QBDM,B0CZTMXJRX,B0D15QRTBG,B0D1FQPHYF,B0D2KKQMMF,B0D2LX7D4Y,B0D54FP8L1,B0D54HPL8J,B0D5BR7KQ1,B0D69G81GN,B0D69KZX2L,B0D6SYVHXF,B0D6TGRGST,B0D7743B4R,B0D7TDWZVN,B0D854LQLS,B0D967CXLX,B0D9PP29TJ,B0DBLYMRMP,B0DBM18K6D,B0DC2Z3DLQ,B0DC5DYDHL,B0DC5F7P3N,B0DC5FB9BF,B0DCK8LH8D,B0DDKVXKVX,B0DF2VFBFP,B0DFGF6R1Y,B0DG55T6J3,B0DG5BJNRK,B0DG6G915N,B0DGY1PDFY,B0DHGGM5NS,B0DHGLZ7ZX,B0DHGRZYJ8,B0DHGV7SSP,B0DHSSM22V,B0DHXDCYDJ,B0DHXDF26H,B0DHZRR3X8,B0DHZRRM8V,B0DJ9MX9RC,B0DJ9NQQ2Y,B0DJ9PTJXX,B0DJBL55WS,B0DJHHTQ25,B0DKG98XKP,B0DL6W4Y4F,B0DL6ZMT16,B0DL79GY4Y,B0DL7F53X8,B0DL7MRK1K,B0DL7MT14Q,B0DL7P31DM,B0DL7QJKTZ,B0DLFXQ3BD,B0DLV9515W,B0DMVJ8BZY,B0DMVJBNRL,B0DN1F784L,B0DN9GD564,B0DNG7LCRW,B0DNX2MRHF,B0DPSJ2QMM,B0DQKXVKGG,B0DQLF1WS6,B0DQLGSYB7,B0DR7CH2KV,B0DRV2BXFG,B0DSHVTFVL,B0DSM47PT9,B0DT4X44PC,B0DTKD1N2N,B0DVBCQN3J,B0DVT4DVFM,B0DVT6WWQ1,B0DVT7FLJ1,B0DVT7VKBG,B0DVZMWYMM,B0DVZPKP7C,B0DW4FCWGT,B0DW4FCXMR,B0DWLTGHFW,B0DWLVD4HN,B0DXD78MZN,B0DXLJ9WBP,B0DY762LNF,B0F1WWH7S8,B0F1WWKMTK,B0F1X5SV5J,B0F1XBFVBR,B0F1XDX2Y1,B0F225NQS2,B0F2B1C8Q5,B0F2B2SL4J,B0F2B3G64L,B0F2B5PWVD,B0F2B5SJWB,B0F2B5WF3H,B0F2F99G89,B0F2FBT4KN,B0F2FD16RY,B0F2FJY1Z9,B0F2G44G93,B0F2GBR9CN,B0F347F1B5,B0F3CL22FY,B0F4DP5FSY,B0F4RLN4HT,B0F54QRQVN,B0F5QRS2MM,B0F5ZW8J7V,B0F6LTDN2Z,B0F7T9YKHP,B0F847J1XL,B0F847L6QJ,B0F88F62TC,B0F8N6P54Q,B0F8QV2MJ8,B0F9ZYQR3K,B0FB1JJH4H,B0FBMFJJ44,B0FCHN6X98,B0FCPS4RFJ,B0FCZNVGSB,B0FCZZNFRD,B0FD9Q8C7R,B0FDKPQBSV,B0FGVVD8HR,B0FGVWFHPX,B0FJMHBKV3,B0FJMHD6WL,B0FK6CC71N,B0FK6QRLMN,B0FK6RJRB9,B0FK6W6NG1,B0FKHPTJ8P,B0FKJ7SFY4,B0FLQQGG1X,B0FLR8L76L,B0FM6YPD87,B0FNX6SSYY,B0FP1VCNXW,B0FPQQGND1,B0FPQQLKFR,B0FSS4MDXG,B0FSSFZY63,B0FSSRTWS3,B0FSSS5M6Z,B0FSSS6QFL,B0FSSX8PSJ,B0FSSY16W6,B0FT2WT32G,B0FT2WT8XY,B0FT2WTLJ6,B0FT2WZ5G7,B0FT2WZ5Q3,B0FT2ZN4B1,B0FT3397MC,B0FT3517LN,B0FT364Q67,B0FT368GB8,B0FT391BPP,B0FT398WSK,B0FT3P8WHF,B0FT3P8WLY,B0FT3P9XZ3,B0FT3VFV3T,B0FT3VLJW5,B0FT3VLJWW,B0FT3Y8JFS,B0FT3YJYDF,B0FT3Z1FJS,B0FT3Z1HKV,B0FT3Z5767,B0FT3Z7M7K,B0FT3ZBJSZ,B0FT3ZC1TV,B0FT41VT7M,B0FT42D5YC,B0FT42WXZV,B0FT434JJF,B0FT438PYK,B0FT443F8N,B0FT4544PR,B0FT4G323X,B0FTG2X1RN,B0FTG63MPJ,B0FV9519RT,B0FVC9KRKD,B0FVC9M8SP,B0FVCFYTT8,B0FVCG5YHN,B0FVCGTYH4,B0FVCWHSLB,B0FVF1S7DJ,B0FVF4TYJZ,B0FVFPTJZ6,B0FVFQR39N,B0FVFS3K3R,B0FVFSQJ95,B0FVFTB783,B0FVG1KVHJ,B0FVX8GB5G,B0FVX9TQRX,B0FVXFLC9P,B0FVXFXDL6,B0FVXG5DC9,B0FVXGNCPB,B0FVXHBWNB,B0FW25YF5R,B0FW25YG11,B0FW28ZTX4,B0FW2CSG76,B0FW2RGQDR,B0FW2SY7Q6,B0FW2ZSCCJ,B0FW31KV9V,B0FW3WJYP4,B0FW6STWKF,B0FW79KM3T,B0FW7B675X,B0FW7DGPM1,B0FW7VC98Z,B0FW7VJK58,B0FW7Y2CB1,B0FW9BPMHK,B0FWB1M444,B0FWB6JF62,B0FWD7JL3P,B0FWD88KJJ,B0FWD88WXC,B0FWD94MNW,B0FWD9MRBM,B0FWD9PTG4,B0FWDBDZ3H,B0FWDC8Y4V,B0FWDDQ153,B0FXRJ85GY,B0FY3JM5RL,B0G1CCJYJS,B0G1HK3PPN,B0G1SLCXGM,B0G2Y5RCNY,B0G38TDF2J,B0G38Y1J9C,B0G3N7DPQP,B0G4WJVHKB,B0G4XV84Q4,B0G5QZ1P8M,B0G6DRYG1Q,B0G6DSS288,B0G6DZ9KD9,B0G6DZPQTJ,B0G6F8BS3G,B0G6F8TFXN,B0G6F9F4W6,B0G6FCL2Z4,B0G6FHCFJ6,B0G6FMRVGH,B0G6FR49DM,B0G6FWD8N7,B0G6G4CVCS,B0GCH26V8S,B0GDGYY5KZ,B0GJRQPKF3,B0GJSQ3C6C,B0GJSWQHYS,B0GL8N9VKD,B0GL8TW94W,B0GL8Z7XPG,B0GL9BJ7TT,B0GM343VM3,B0GM3RBQRQ,B0GMY99Z72,B0GNMKX7R1,B0GNN3TG8M,B0GNSJBNQM,B0GS9PY4KD,B0GW5Q93ZL,B0GXBS4VZS,B0GXBYV3W6,B0GXXR5L93,B0GYYX9YQP,B0GZP6H2PH,B0GZPBHYG3,B0GZPM3H4F,B0H2HV35NT,B0H2JSQ9NB,B0H2PZQJY9,B0H2SFKTY4,B0H3MDPJJN,B0H41LXBGQ,B0H55C53R1,B0H55JK6N2,B0H72W8BTV,B0H83F8HFD,B0H83NB45Z,B0HBNLP293,B0HBX8YCQ2,B0HBXLCNP2,B0HFB38CVT,B0HFG1N34G,B0HFG39F9Y,B0HFG6KBL8,B0HFGCGKHR,B0HFGFH287,B0HFGHBST8,B0HFGHKGYL,B0HFK2TJWY,B0HHDYSVYV,B0HHFHYKL7,B0HK1FLZDL,B0HK28ZCH9,B0HK8R155L,B0HKJPJH5S,B0HKK255YX,B0HKSSPP73,B0HKT2WW47,B0HLLBQGG9,B0HLLFFPZ4,B0HLLJ3Q2B,B0HLPRP7CR,B0HLPTNWXN,B0HLQ4BWNP,B0HLWDS8FK,B0HLZLLH1V,B0HLZPQK97,B0HLZQWJ3B,B0HLZS9T13,B0HMXCW1Y9,B0HN53FJ5G,B0HN5KXTVX,B0HNXV5GXD,B0HPCV4P5S,B0HPYCJ5K7,B0HQ169QDM,B0HQ169WL4,B0HQ1BWTKR,B0HQ48WK6Y,B0HQ49L4TH,B0HQ49WSH3,B0HQ4HQ1ZH,B0HQ4HXKJK,B0HQDGFCR5,B0HQDHVPWT,B0HQDQT2FT,B0HQFBZ587,B0HQWRBXLY,B0HQWT9214,B0HQWTWVNV,B0HQX669C5,B0HQXFCJDF,B0HR66RN38,B0HR696WD2,B0HRVCZJ7W,B0HRVQKPK2').split(',').forEach(function (a) { KNOWN[a] = 1; });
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
  /* Price verification, from the tracker Worker (the only public read on it).
     The site never shows a price; this only tells the UI whether a deal's price
     was actually checked recently, so a card is never treated as confirmed
     when it isn't. age is seconds since the tracker last verified the price. */
  var VERIFIED_API = 'https://amazon-eg-price-tracker.mosaa31.workers.dev/api/deals/verified?limit=100';
  var FRESH_SEC = 6 * 3600;
  var VERIFIED = {};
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


  function loadVerified() {
    return fetch(VERIFIED_API, { cache: 'no-store' }).then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    }).then(function (j) {
      if (j && Number(j.fresh_sec) > 0) FRESH_SEC = Number(j.fresh_sec);
      var list = (j && j.deals) || [];
      for (var i = 0; i < list.length; i++) {
        var v = list[i];
        if (!v || !v.asin) continue;
        VERIFIED[String(v.asin).toUpperCase()] = {
          age: Number(v.verified_age_sec) || 0,
          at: Number(v.price_verified_at) || 0,
          source: v.price_source || ''
        };
      }
      window.TK_VERIFIED = VERIFIED;
      annotate();
      return VERIFIED;
    }).catch(function () {
      window.TK_VERIFIED = VERIFIED;
      return VERIFIED;
    });
  }


  function isVerifiedFresh(asin, maxAgeSec) {
    var v = VERIFIED[String(asin || '').toUpperCase()];
    if (!v) return false;
    return v.age <= (maxAgeSec || FRESH_SEC);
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
  loadVerified();
  setInterval(function () { if (!document.hidden) load(false); }, REFRESH_MS);
})();
