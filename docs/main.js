const el=id=>document.getElementById(id), money=n=>"₹"+(n/100).toLocaleString("en-IN",{maximumFractionDigits:2}),cash=h=>["revenue","spent","price","amount","total"].includes(h)
let py,result,filtered
function node(tag,text){let x=document.createElement(tag);x.textContent=text;return x}
function render(fresh=false){
 if(fresh){syncLines();el("period").value="";el("report").value="Products";el("measure").value="Revenue"}
 el("search").value=""
 py.globals.set("period",el("period").value)
 py.globals.set("report",el("report").value)
 result=JSON.parse(py.runPython("analyse(period,report)"))
 if(fresh)el("period").replaceChildren(new Option("All months",""),...result.months.map(m=>new Option(new Date(m+"-01T00:00:00").toLocaleString("en",{month:"short",year:"numeric"}),m)))
 let [total,n,buyers]=result.metrics
 el("cards").replaceChildren(...[["Revenue",money(total),"↗"],["Paid orders",n,"▤"],["Average order",n?money(total/n):"—","÷"],["Buyers",buyers,"◎"]].map(([label,value,icon])=>{
 let a=node("article","");a.append(node("i",icon),node("small",label),node("b",value));return a}))
 el("sql").textContent=result.sql
 el("head").replaceChildren(node("tr",""))
 result.headers.forEach(h=>el("head").firstChild.append(node("th",h.replace("_"," "))))
 bars();table()
}
function bars(){
 let k=el("measure").value==="Revenue"?3:2,p=[...result.products].sort((a,b)=>b[k]-a[k]),total=p.reduce((a,b)=>a+b[k],0)
 el("bars").replaceChildren()
 for(let row of p.slice(0,20)){
 let v=row[k],pct=total?100*v/total:0,label=node("div",""),track=node("div",""),fill=node("div","")
 label.className="bar";label.append(node("span",row[1]),node("b",(k===3?money(v):v+" units")+" · "+pct.toFixed(1)+"%"))
 track.className="track";fill.style.width=pct+"%";track.append(fill);el("bars").append(label,track)
 }
 el("insight").textContent=(total?p[0][1]+" accounts for "+(100*p[0][k]/total).toFixed(1)+"% of "+(k===3?"revenue":"units sold")+". ":p.length?"Zero paid revenue. ":"No paid orders. ")+result.cancelled+" cancelled orders excluded."+(p.length>20?" Showing the top 20.":"")
}
function table(){
 let term=el("search").value.toLowerCase().trim()
 filtered=result.data.filter(row=>row.some((x,i)=>String(cash(result.headers[i])?x/100:x).toLowerCase().includes(term)))
 el("body").replaceChildren(...filtered.slice(0,200).map(row=>{
 let tr=node("tr","");row.forEach((x,i)=>tr.append(node("td",cash(result.headers[i])?money(x):x)));return tr}))
 el("count").textContent=filtered.length?Math.min(200,filtered.length)+" of "+filtered.length+" rows · Export all matches":"No matching rows"
 el("download").disabled=!filtered.length
}
el("download").onclick=()=>{
 let csv=[result.headers,...filtered.map(row=>row.map((x,i)=>cash(result.headers[i])?(x/100).toFixed(2):x))].map(row=>row.map(x=>'"'+String(x).replaceAll('"','""')+'"').join(",")).join("\r\n")
 let a=node("a","");a.href=URL.createObjectURL(new Blob([csv],{type:"text/csv"}));a.download=el("report").value+".csv";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)
}
el("quiz").onclick=e=>{if(e.target.tagName==="BUTTON")el("answer").textContent=e.target.textContent==="1"?"Correct! One order, two lines and three units.":"Try again. Count the receipts."}
el("report").onchange=el("period").onchange=()=>render()
el("measure").onchange=bars;el("search").oninput=table
el("upload").onclick=()=>{el("error").textContent="";el("file").value="";el("modal").showModal()}
el("close").onclick=()=>el("modal").close()
el("reset").onclick=()=>{if(!replaceOK())return;dirty=false;demo=true;py.runPython("load()");render(true);el("source").textContent="Demo stationery shop · Paid orders only";el("reset").hidden=true}
el("apply").onclick=async()=>{
 let f=el("file").files[0]
 if(!f||!f.name.toLowerCase().endsWith(".csv")||f.size>2000000){el("error").textContent="Choose a CSV up to 2 MB.";return}
 try{
 if(!replaceOK())return
 py.globals.set("incoming",new TextDecoder("utf-8",{fatal:true}).decode(await f.arrayBuffer()))
 py.runPython("load(incoming)")
 dirty=false;demo=false;render(true);el("source").textContent=f.name+" · Paid orders only";el("reset").hidden=false;el("modal").close()
 }catch(e){el("error").textContent=e.message.split("ValueError: ")[1]?.trim()||"Check the CSV encoding and quotation marks."}
 finally{py.globals.delete("incoming")}
}
async function start(){
 try{
 py=await loadPyodide({indexURL:new URL("runtime/",location.href).href})
 await py.loadPackage("sqlite3")
 for(let name of ["shop.sql","engine.py"]){let r=await fetch(name+"?v=4b");if(!r.ok)throw Error(name);py.FS.writeFile(name,await r.text())}
 py.runPython("exec(open('engine.py').read())")
 render(true);el("dashboard").hidden=false;el("status").hidden=true;el("add").disabled=el("period").disabled=el("upload").disabled=false
 }catch(e){console.error(e);el("status").textContent="Could not load the analysis tools. Refresh to retry."}
}
let lines=[], editing=-1, offset=0, demo=true, dirty=false
const fields=["oid","buyer","day","item","qty","price","payment"]
function replaceOK(){return !dirty||confirm("Replace your edited sales? Save all as CSV first if you need a copy.")}
function syncLines(){
 lines=JSON.parse(py.runPython("json.dumps(records)"))
 el("lineCount").textContent=lines.length+" sales lines · All months"
 el("backup").disabled=!lines.length
 el("notice").textContent=""
}
el("backup").onclick=()=>{
 const a=node("a","")
 a.href=URL.createObjectURL(new Blob([py.runPython("export_lines(records)")],{type:"text/csv;charset=utf-8"}))
 a.download="papertrail-sales.csv";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)
}
function updateTotal(){
 el("amount").textContent=money(Math.round(Number(el("price").value)*100)*Number(el("qty").value))
}
function openForm(i){
 editing=i
 const now=new Date()
 const today=new Date(now-now.getTimezoneOffset()*60000).toISOString().slice(0,10)
 const row=lines[i]||[demo?1:nextID(),"",today,"",1,"","Paid"]
 fields.forEach((id,k)=>el(id).value=row[k])
 el("fresh").checked=demo&&i<0
 el("startFresh").hidden=!demo||i>=0
 el("startFresh").style.display=demo&&i<0?"block":"none"
 el("heading").textContent=i<0?"Add sale":"Edit sale"
 el("hint").textContent=i<0?"Use the same ID, date, customer and status to add another product to one order.":"Customer, date and status apply to the whole order. Change the ID to move only this line."
 el("problem").textContent=""
 updateTotal();el("editor").showModal()
}
function nextID(){const n=Math.max(0,...lines.map(row=>row[0]))+1;return n<1e15?n:""}
el("fresh").onchange=()=>el("oid").value=el("fresh").checked?1:nextID()
el("saleForm").oninput=updateTotal
el("cancel").onclick=()=>el("editor").close()
el("add").onclick=()=>openForm(-1)
function change(index,row,fresh=false){
 py.globals.set("payload",JSON.stringify({index,row,fresh}))
 try{py.runPython("change(payload)")}finally{py.globals.delete("payload")}
 demo=false;dirty=true;render(true)
 el("reset").hidden=false
 el("source").textContent="Edited sales · Paid orders only"
 el("notice").textContent=row===null?"Sale line deleted.":index<0?"Sale added.":"Changes saved."
 if(el("ledger").open)showLines()
}
function message(e){return e.message.split("ValueError: ")[1]?.trim()||"Could not save. Check the fields and try again."}
el("saleForm").onsubmit=e=>{
 e.preventDefault()
 try{
  change(editing,fields.map(id=>el(id).value.trim()),el("fresh").checked)
  el("editor").close()
 }catch(err){el("problem").textContent=message(err)}
}
function showLines(){
 const q=el("find").value.trim().toLowerCase()
 const ids=lines.map((_,i)=>i).filter(i=>lines[i].join(" ").toLowerCase().includes(q))
 offset=Math.min(offset,Math.max(0,Math.floor((ids.length-1)/20)*20))
 const list=el("lineList")
 list.replaceChildren();list.scrollTop=0
 for(const i of ids.slice(offset,offset+20)){
  const [id,name,date,item,qty,price,status]=lines[i]
  const div=node("div",""),info=node("div",""),actions=node("div","")
  div.className="line row";actions.className="row"
  info.append(node("b","#"+id+" · "+item+" × "+qty+" · "+money(Math.round(price*100)*qty)),node("br",""),node("small",name+" · "+date+" · "+status))
  const edit=node("button","Edit"),del=node("button","Delete")
  edit.onclick=()=>openForm(i);del.className="danger"
  del.onclick=()=>{
   if(!confirm("Delete "+item+" from order #"+id+"? Only this product line will be removed."))return
   try{change(i,null)}catch(e){alert(message(e))}
  }
  actions.append(edit,del);div.append(info,actions);list.append(div)
 }
 el("pageNo").textContent=ids.length?(offset+1)+"–"+Math.min(offset+20,ids.length)+" of "+ids.length:"No sales found"
 el("prev").disabled=!offset;el("next").disabled=offset+20>=ids.length
}
el("manage").onclick=()=>{offset=0;el("find").value="";showLines();el("ledger").showModal()}
el("done").onclick=()=>el("ledger").close()
el("find").oninput=()=>{offset=0;showLines()}
el("prev").onclick=()=>{offset-=20;showLines()}
el("next").onclick=()=>{offset+=20;showLines()}
start()
