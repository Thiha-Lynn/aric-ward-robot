"use strict";
(() => {
  const dialog=$("planner");
  let active=3, wasPaused=false;
  function redraw(){
    const f=n=>"฿"+n.toLocaleString("en-US");
    const values=Array.from(dialog.querySelectorAll("input"),i=>i.valueAsNumber);
    const valid=values.every(n=>Number.isInteger(n)&&n>=0&&n<=10000000);
    const parts=values.reduce((a,b)=>a+b,0);
    const reserve=active===1?3200:Math.ceil(parts*.15);
    const cost=parts+reserve, margin=25000-cost;
    show("parts",valid?f(parts):"—");show("reserve",valid?f(reserve):"—");show("total",valid?f(cost):"—");
    show("margin",valid?(f(Math.abs(margin))+(margin>=0?" left":" over cap")):"Use whole baht amounts");
    $("margin").className=valid&&margin>=0?"":"warn";
    $("savecost").disabled=!valid;
  }
  function choose(){
    active=+$("build").value;
    $("prices").innerHTML=budgets.map(r=>`<tr><td>${r[0]}</td><td><input aria-label="${r[0]} THB" type="number" value="${r[active]}" min="0" max="10000000" step="1"></td><td>${r[4]}</td></tr>`).join("");
    show("basis",["","ARIC’s published scope with fixed ฿3,200 reserve. Zero lines were bundled or unspecified.","8 GB reprice with chassis, power and bumper allowances, plus 15% reserve.","4 GB lab base with an existing tablet. Camera, separate screen and cold hardware deferred. Includes 15% reserve."][active]);
    redraw();
  }
  $("openplan").onclick=()=>{
    wasPaused=paused;setPause(true);render();dialog.showModal();
  };
  dialog.onclose=()=>{setPause(wasPaused);render();};
  $("dismiss").onclick=()=>dialog.close();
  $("prices").oninput=redraw;$("build").onchange=choose;$("defaults").onclick=choose;
  $("savecost").onclick=()=>{
    const rows=Array.from(dialog.querySelectorAll("input"),(el,i)=>[budgets[i][0],el.valueAsNumber]);
    const sum=rows.reduce((a,r)=>a+r[1],0),reserve=active===1?3200:Math.ceil(sum*.15);
    const data=[["Budget case",$("build").selectedOptions[0].text],["Component","THB"],...rows,["Contingency",reserve],["Total",sum+reserve],["Cap remaining",25000-sum-reserve]].map(row=>row.join(",")).join("\n");
    const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([data],{type:"text/csv"}));a.download="aric-costs.csv";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000);
  };
  choose();
})();
