(function(){
  var SNAP='/data/deals.json';
  var CATS={care:'عناية شخصية',other:'متنوع',electronics:'إلكترونيات',home:'مستلزمات منزل',fashion:'أزياء',kids:'أطفال',grocery:'بقالة',sports:'رياضة',cam:'كاميرات',hairmask:'عناية بالشعر',vacuum:'مكانس',cookware:'أدوات مطبخ',beauty:'تجميل',health:'صحة',pets:'حيوانات',office:'مكتب',auto:'سيارات',toys:'ألعاب'};
  function cairoDayStart(){ var n=new Date(); var c=new Date(n.getTime()+ (n.getTimezoneOffset()+180)*60000); c.setHours(0,0,0,0); return Math.floor((c.getTime() - (n.getTimezoneOffset()+180)*60000)/1000); }
  function el(t,c,txt){ var e=document.createElement(t); if(c)e.className=c; if(txt!=null)e.textContent=txt; return e; }
  function card(d){
    var a=el('article','deal'); a.setAttribute('data-asin',d.asin);
    var media=el('div','deal-media'); var img=el('img'); var u=d.img||''; if(u.indexOf('/images/I/')>0&&u.indexOf('._')<0){u=u.replace(/\.jpg$/,'._AC_UL320_.jpg');} img.src=u; img.alt=d.title||''; img.width=300; img.height=300; img.loading='lazy'; img.decoding='async'; media.appendChild(img);
    var body=el('div','deal-body');
    body.appendChild(el('span','chip',CATS[d.cat]||'متنوع'));
    body.appendChild(el('h2','deal-title',d.title||d.asin));
    body.appendChild(el('p','live-note','السعر والحالة على أمازون، وبيتغيروا في أي وقت.'));
    var b1=el('a','btn btn-deal','شوف على أمازون'); b1.href='https://www.amazon.eg/dp/'+d.asin+'?tag=takhfidaty00-21'; b1.target='_blank'; b1.rel='nofollow sponsored noopener';
    var b2=el('a','btn btn-outline','التفاصيل'); b2.href='/p/'+d.asin;
    body.appendChild(b1); body.appendChild(b2);
    a.appendChild(media); a.appendChild(body); return a;
  }
  var box=document.getElementById('deals-today'), st=document.getElementById('today-status');
  fetch(SNAP,{cache:'no-store'}).then(function(r){return r.json();}).then(function(j){
    var all=(j&&j.deals)||[]; var start=cairoDayStart();
    var today=all.filter(function(d){return (d.first||0)>=start;});
    today.sort(function(x,y){return (y.first||0)-(x.first||0);});
    if(!today.length){ today=all.slice().sort(function(x,y){return (y.first||0)-(x.first||0);}).slice(0,24); st.textContent='مفيش عروض جديدة النهاردة لحد دلوقتي — دي أحدث العروض اللي دخلت.'; }
    else { st.textContent=''; }
    var cats={}; today.forEach(function(d){cats[d.cat]=1;});
    document.getElementById('today-count').textContent=today.length;
    document.getElementById('today-cats').textContent=Object.keys(cats).length;
    if(j&&j.data_as_of){ var t=new Date(j.data_as_of*1000); document.getElementById('today-asof').textContent=t.toLocaleTimeString('ar-EG',{hour:'2-digit',minute:'2-digit'}); }
    var frag=document.createDocumentFragment(); today.slice(0,120).forEach(function(d){frag.appendChild(card(d));}); box.appendChild(frag);
  }).catch(function(){ st.textContent='مش قادرين نجيب العروض دلوقتي — جرّب تحديث الصفحة.'; });
})();
