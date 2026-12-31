let items=[];
const list=document.getElementById("list");
function esc(s){const d=document.createElement("div");d.textContent=s||"";return d.innerHTML}
function render(f=""){
  const q=f.toLowerCase();
  list.innerHTML=items.filter(i=>(i.baslik+i.yorum+i.etiketler.join(" ")).toLowerCase().includes(q)).map(i=>`
  <article class="card"><span class="src">${esc(i.kaynak)} · ${esc(i.tarih)}</span>
  <h2>${esc(i.baslik)}</h2>
  <p class="yorum">🤖 ${esc(i.yorum)}</p>
  ${i.etiketler.map(t=>`<span class="tag">#${esc(t)}</span>`).join("")}
  <p><a href="${esc(i.link)}" target="_blank" rel="noopener">Orijinal habere git →</a></p></article>`).join("")||"<p>Henüz haber yok.</p>";
}
fetch("news.json?"+Date.now()).then(r=>r.json()).then(d=>{items=d;render()});
document.getElementById("q").addEventListener("input",e=>render(e.target.value));
