const el=id=>document.getElementById(id), money=n=>"₹"+(n/100).toLocaleString("en-IN",{maximumFractionDigits:2}),cash=h=>["revenue","spent","price","amount","total"].includes(h)
let py,result,filtered
function node(tag,text){let x=document.createElement(tag);x.textContent=text;return x}
function render(fresh=false){
 if(fresh){el("period").value="";el("report").value="Products";el("measure").value="Revenue"}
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
el("reset").onclick=()=>{py.runPython("load()");render(true);el("source").textContent="Demo stationery shop · Paid orders only";el("reset").hidden=true}
el("apply").onclick=async()=>{
 let f=el("file").files[0]
 if(!f||!f.name.toLowerCase().endsWith(".csv")||f.size>2000000){el("error").textContent="Choose a CSV up to 2 MB.";return}
 try{
 py.globals.set("incoming",new TextDecoder("utf-8",{fatal:true}).decode(await f.arrayBuffer()))
 py.runPython("load(incoming)")
 render(true);el("source").textContent=f.name+" · Paid orders only";el("reset").hidden=false;el("modal").close()
 }catch(e){el("error").textContent=e.message.split("ValueError: ")[1]?.trim()||"Check the CSV encoding and quotation marks."}
 finally{py.globals.delete("incoming")}
}
async function start(){
 try{
 py=await loadPyodide({indexURL:new URL("runtime/",location.href).href})
 await py.loadPackage("sqlite3")
 for(let name of ["shop.sql","engine.py"]){let r=await fetch(name);if(!r.ok)throw Error(name);py.FS.writeFile(name,await r.text())}
 py.runPython("exec(open('engine.py').read())")
 render(true);el("dashboard").hidden=false;el("status").hidden=true;el("period").disabled=el("upload").disabled=false
 }catch(e){console.error(e);el("status").textContent="Could not load the analysis tools. Refresh to retry."}
}
start()
