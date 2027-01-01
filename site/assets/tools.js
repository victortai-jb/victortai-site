/* Rent estimate, factory finder and move-in cost. Nothing is stored or sent; WhatsApp opens only when the button is tapped. */
(function(){
  var $=function(id){return document.getElementById(id)};
  var num=function(id){var x=parseFloat(String($(id).value).replace(/[, ]/g,""));return isFinite(x)&&x>0?x:0};
  var rm=function(n){return "RM"+Math.round(n).toLocaleString("en-MY")};
  var r50=function(n){return Math.round(n/50)*50};
  var wa=function(lines){return "https://wa.me/60177757229?text="+encodeURIComponent(lines.join("\n"))};
  var bind=function(f,fn){$(f).addEventListener("input",fn);$(f).addEventListener("submit",function(e){e.preventDefault()});fn()};
  var json=function(id){return JSON.parse($(id).textContent)};

  function worth(){
    var D=json("market-data");
    bind("worth-form",function(){
      var k=$("worth-kind").value,a=$("worth-area").value,s=num("worth-size"),c=D.cells[k][a],all=D.cells[k]._all,ok=c.n>=D.min;
      $("worth-sizelab").textContent=k==="ind"?"Built-up area":"Area of one floor";
      $("worth-hint").textContent=k==="ind"?"Use the built-up area, not the land area.":"For a 22 x 70 shoplot, one floor is 1,540 sqft.";
      var type=$("worth-kind").selectedOptions[0].text,est="";
      if(!s){$("worth-lab").textContent="Estimated asking rent";$("worth-out").textContent="Type in the size";$("worth-sub").textContent="";$("worth-note").textContent=""}
      else if(ok){
        est=rm(r50(c.p25*s))+" to "+rm(r50(c.p75*s));
        $("worth-lab").textContent="Similar units are asking, per month";
        $("worth-out").textContent=est;
        $("worth-sub").textContent="Middle: "+rm(r50(c.median*s))+" a month, at RM"+c.median.toFixed(2)+" per sqft.";
        $("worth-note").textContent="Based on "+c.n+" units in "+a+", asking RM"+c.p25.toFixed(2)+" to RM"+c.p75.toFixed(2)+" per sqft. An estimate from asking rents, not a valuation.";
      }else{
        $("worth-lab").textContent=a;
        $("worth-out").textContent="Not enough data";
        $("worth-sub").textContent="We found "+c.n+(c.n===1?" unit":" units")+" here. We need at least "+D.min+" to show a range.";
        $("worth-note").textContent="For reference, all areas together ask RM"+all.p25.toFixed(2)+" to RM"+all.p75.toFixed(2)+" per sqft ("+all.n+" units). Your area may be quite different, so ask Victor for a proper check.";
      }
      var m=["Hi Victor, I used the rent estimate on your website.","","Type: "+type,"Area: "+a];
      if(s)m.push("Size: "+s.toLocaleString("en-MY")+" sqft");
      if(est)m.push("Estimate shown: "+est+" a month");
      m.push("","Can you check what my unit can really get?");
      $("worth-wa").href=wa(m);
    });
  }

  function finder(){
    var D=json("find-data");
    var band=function(s){return D.size[s<5000?0:s<10000?1:s<20000?2:3]};
    bind("find-form",function(){
      var deal=$("find-deal").value,s=num("find-size"),p=num("find-amp"),h=num("find-ht"),b=num("find-budget"),rent=deal==="rent";
      $("find-budlab").textContent=rent?"Budget a month":"Budget to buy";
      var rows=D.units.filter(function(u){return u[deal]}).map(function(u){
        var ck=[];
        var add=function(want,have,ok,yes,no,ask){if(want)ck.push(have==null?["ask",ask]:ok?["ok",yes]:["no",no])};
        add(s,u.sqft,u.sqft>=s*.9,(u.sqft||0).toLocaleString("en-MY")+" sqft","Smaller: "+(u.sqft||0).toLocaleString("en-MY")+" sqft","Size to confirm");
        add(p,u.amp,u.amp>=p,u.amp+" amp","Only "+u.amp+" amp","Power to confirm");
        add(h,u.ht,u.ht>=h,u.ht+" ft high","Only "+u.ht+" ft high","Height to confirm");
        add(b,u[deal],u[deal]<=b,"Within budget","Over budget by "+rm(u[deal]-b),"Price to confirm");
        var c=function(t){return ck.filter(function(x){return x[0]===t}).length};
        return {u:u,ck:ck,no:c("no"),ask:c("ask")};
      }).sort(function(x,y){return x.no-y.no||x.ask-y.ask});
      var fit=rows.filter(function(r){return !r.no}),near=rows.filter(function(r){return r.no===1});
      var conf=fit.some(function(r){return r.ask});
      $("find-head").textContent=fit.length?(fit.length===1?"1 unit could fit":fit.length+" units could fit"):"No exact match on this site";
      var sub=fit.length?(conf?"Some details still need the owner to confirm.":"Ask for a viewing, or send your requirement."):(near.length?"The closest units are below. ":"")+"Send your requirement and Victor will look further.";
      var z=s?band(s):null;
      if(rent&&z&&z.n>=D.min)sub+=" Factories of this size in Johor Bahru are asking about "+rm(r50(z.p25*s))+" to "+rm(r50(z.p75*s))+" a month.";
      $("find-sub").textContent=sub;
      var L=$("find-list");L.textContent="";
      fit.concat(near).forEach(function(r){
        var el=document.createElement("a");el.className="fcard";el.href=r.u.url;
        var put=function(tag,cls,txt,to){var e=document.createElement(tag);e.className=cls;e.textContent=txt;(to||el).appendChild(e);return e};
        put("span","ltag",r.u.a+(r.no?" · Close match":""));put("h3","",r.u.t);put("span","lprice",rent?rm(r.u.rent)+"/mo":r.u.price.split(" · ")[0]);
        var t=put("span","tags","");r.ck.forEach(function(x){put("span","tag "+x[0],x[1],t)});
        put("span","textlink","View unit ›");L.appendChild(el);
      });
      var m=["Hi Victor, I found you through your website.","","Looking for a factory to "+(rent?"rent":"buy")];
      if(s)m.push("Built-up: "+s.toLocaleString("en-MY")+" sqft");
      if(p)m.push("Power: "+p+" amp");
      if(h)m.push("Clear height: "+h+" ft");
      if(b)m.push("Budget: "+rm(b)+(rent?" a month":""));
      if(fit.length){m.push("","Units I saw:");fit.forEach(function(r){m.push("- "+r.u.t)})}
      $("find-wa").href=wa(m);
    });
  }

  /* Estimate: yearly rent / 250 rounded up, x years, + RM10 once. The Act's own bands are RM1 (to 1 yr) and RM3 (over 1 to 3 yrs) per RM250. */
  window.vtStamp=function(rent,years){var u=Math.ceil(Math.round(rent*12*100)/100/250);return {est:u*years+10,act:u*(years<=1?1:3)+10}};
  function movein(){
    bind("move-form",function(){
      var r=num("move-rent"),y=+$("move-years").value,st=r?vtStamp(r,y):{est:0,act:0},fee=r*num("move-fee");
      var mth=function(id){var n=num(id);return n+(n===1?" month":" months")};
      var L=[["Advance rent, "+mth("move-adv"),r*num("move-adv")],["Security deposit, "+mth("move-sec"),r*num("move-sec")]];
      if(num("move-util"))L.push(["Utility deposit, "+mth("move-util"),r*num("move-util")]);
      if(fee)L.push(["Agent fee with 8% service tax",fee*1.08]);
      L.push(["Stamping fee (estimate)",st.est]);
      var box=$("move-lines"),tot=0;box.textContent="";
      L.forEach(function(x){tot+=x[1];var d=document.createElement("div");d.className="cost";var a=document.createElement("span"),b=document.createElement("b");a.textContent=x[0];b.textContent=rm(x[1]);d.appendChild(a);d.appendChild(b);box.appendChild(d)});
      var dep=r*(num("move-sec")+num("move-util"));
      $("move-total").textContent=r?rm(tot):"Type in the rent";
      $("move-sub").textContent=r?rm(dep)+" of this is deposit, normally returned at the end if the terms are met.":"";
      $("move-stampnote").textContent=r&&st.act>st.est?"Prepare a little more for stamping. Under the Stamp Act bands, a "+y+"-year tenancy at this rent comes to "+rm(st.act)+", which is "+rm(st.act-st.est)+" more than the estimate above. LHDN decides the final amount.":"The stamping fee is an estimate. LHDN decides the final amount.";
      $("move-wa").href=wa(["Hi Victor, I used the move-in cost calculator on your website.","","Factory rent: "+rm(r)+" a month","Tenancy: "+y+(y===1?" year":" years"),"Estimated cash needed: "+rm(tot),"","Can you help me check this?"]);
    });
  }
  window.initTools=function(){if($("worth-form"))worth();if($("find-form"))finder();if($("move-form"))movein()};
})();
