from fastapi import FastAPI, Form, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import os

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

os.makedirs("database", exist_ok=True)

def init_db():
    conn = sqlite3.connect("database/db.sqlite")
    conn.execute("CREATE TABLE IF NOT EXISTS brands (id INTEGER PRIMARY KEY, name TEXT, discount REAL, margin REAL)")
    conn.execute("CREATE TABLE IF NOT EXISTS quotes (id INTEGER PRIMARY KEY, customer TEXT, email TEXT, phone TEXT, status TEXT DEFAULT 'bekliyor', created_at DATETIME DEFAULT CURRENT_TIMESTAMP)")
    conn.commit()
    conn.close()

init_db()

HTML = """<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Şahin Yatırım - Teklif Sistemi</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:Arial,sans-serif;background:#1e3a5f;min-height:100vh;display:flex;align-items:center;justify-content:center}
.container{background:white;padding:40px;border-radius:20px;width:90%;max-width:500px;box-shadow:0 20px 60px rgba(0,0,0,0.3)}
h1{color:#1e3a5f;text-align:center;margin-bottom:10px}
p.sub{color:#666;text-align:center;margin-bottom:30px}
label{display:block;margin:15px 0 5px;color:#333;font-weight:bold}
input,textarea{width:100%;padding:12px;border:2px solid #ddd;border-radius:8px;font-size:16px}
input:focus,textarea:focus{border-color:#f39c12;outline:none}
button{width:100%;padding:15px;background:#f39c12;color:white;border:none;border-radius:8px;font-size:18px;cursor:pointer;margin-top:20px}
button:hover{background:#e67e22}
.success{background:#d4edda;color:#155724;padding:20px;border-radius:10px;text-align:center;display:none}
.footer{text-align:center;margin-top:30px;color:#666;font-size:14px}
</style>
</head>
<body>
<div class="container">
<h1>🏗️ ŞAHİN YATIRIM</h1>
<p class="sub">B2B Teklif Sistemi</p>
<form id="f" onsubmit="return gonder(event)">
<label>Ad Soyad / Firma *</label>
<input type="text" id="name" required>
<label>E-posta *</label>
<input type="email" id="email" required>
<label>Telefon *</label>
<input type="tel" id="phone" required>
<label>Ürün Listesi (PDF)</label>
<input type="file" id="file" accept=".pdf">
<label>Not</label>
<textarea id="note" rows="3"></textarea>
<button type="submit">📤 Teklif Talebi Gönder</button>
</form>
<div class="success" id="ok">✅ Talebiniz alındı! En kısa sürede dönüş yapılacaktır.</div>
<div class="footer">📍 Trabzon Cd. No:211, Yomra/Trabzon<br>📞 +90 552 214 4888</div>
</div>
<script>
async function gonder(e){
e.preventDefault();
let fd=new FormData();
fd.append('customer',document.getElementById('name').value);
fd.append('email',document.getElementById('email').value);
fd.append('phone',document.getElementById('phone').value);
let r=await fetch('/api/teklif',{method:'POST',body:fd});
if(r.ok){document.getElementById('f').style.display='none';document.getElementById('ok').style.display='block';}
else alert('Hata oluştu');
return false;
}
</script>
</body>
</html>"""

ADMIN = """<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Admin - Şahin Yatırım</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:Arial;background:#f5f5f5}
.login{min-height:100vh;display:flex;align-items:center;justify-content:center;background:#1e3a5f}
.login-box{background:white;padding:40px;border-radius:15px;width:350px}
.login-box h2{text-align:center;margin-bottom:20px;color:#1e3a5f}
.login-box input{width:100%;padding:12px;margin:10px 0;border:1px solid #ddd;border-radius:5px}
.login-box button{width:100%;padding:12px;background:#f39c12;color:white;border:none;border-radius:5px;cursor:pointer}
.admin{display:none}
.header{background:#1e3a5f;color:white;padding:20px;display:flex;justify-content:space-between;align-items:center}
.content{padding:20px}
.card{background:white;padding:20px;border-radius:10px;margin:20px 0;box-shadow:0 2px 10px rgba(0,0,0,0.1)}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.stat{padding:30px;border-radius:10px;color:white;text-align:center}
.stat h2{font-size:40px}
.stat.blue{background:linear-gradient(135deg,#3498db,#2980b9)}
.stat.orange{background:linear-gradient(135deg,#f39c12,#e67e22)}
.stat.green{background:linear-gradient(135deg,#2ecc71,#27ae60)}
table{width:100%;border-collapse:collapse}
th,td{padding:12px;text-align:left;border-bottom:1px solid #ddd}
th{background:#f8f9fa}
.btn{padding:8px 15px;border:none;border-radius:5px;cursor:pointer;margin:2px}
.btn-add{background:#3498db;color:white}
.btn-del{background:#e74c3c;color:white}
.btn-ok{background:#2ecc71;color:white}
.modal{display:none;position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.5);align-items:center;justify-content:center}
.modal-box{background:white;padding:30px;border-radius:10px;width:400px}
.modal-box input{width:100%;padding:10px;margin:10px 0;border:1px solid #ddd;border-radius:5px}
.tabs{display:flex;gap:10px;margin-bottom:20px}
.tab{padding:10px 20px;background:#ddd;border:none;cursor:pointer;border-radius:5px}
.tab.active{background:#1e3a5f;color:white}
.badge{padding:5px 10px;border-radius:20px;font-size:12px}
.badge.pending{background:#fff3cd;color:#856404}
.badge.approved{background:#d4edda;color:#155724}
</style>
</head>
<body>
<div class="login" id="login">
<div class="login-box">
<h2>🔐 Admin Girişi</h2>
<input type="text" id="user" placeholder="Kullanıcı" value="admin">
<input type="password" id="pass" placeholder="Şifre" value="admin123">
<button onclick="giris()">Giriş Yap</button>
</div>
</div>
<div class="admin" id="admin">
<div class="header">
<h2>🏗️ ŞAHİN YATIRIM - Admin</h2>
<button onclick="cikis()" style="background:#e74c3c;color:white;border:none;padding:10px 20px;border-radius:5px;cursor:pointer">Çıkış</button>
</div>
<div class="content">
<div class="tabs">
<button class="tab active" onclick="sekme('dash',this)">📊 Dashboard</button>
<button class="tab" onclick="sekme('marka',this)">🏷️ Markalar</button>
<button class="tab" onclick="sekme('teklif',this)">📋 Teklifler</button>
</div>
<div id="dash">
<div class="stats">
<div class="stat blue"><h2 id="mCnt">0</h2><p>Marka</p></div>
<div class="stat orange"><h2 id="tCnt">0</h2><p>Teklif</p></div>
<div class="stat green"><h2 id="oCnt">0</h2><p>Onaylanan</p></div>
</div>
</div>
<div id="marka" style="display:none">
<button class="btn btn-add" onclick="markaModal()">+ Yeni Marka</button>
<div class="card"><table><thead><tr><th>Marka</th><th>Alış İsk. %</th><th>Kar %</th><th>İşlem</th></tr></thead><tbody id="mList"></tbody></table></div>
</div>
<div id="teklif" style="display:none">
<div class="card"><table><thead><tr><th>Müşteri</th><th>E-posta</th><th>Telefon</th><th>Durum</th><th>Tarih</th><th>İşlem</th></tr></thead><tbody id="tList"></tbody></table></div>
</div>
</div>
</div>
<div class="modal" id="modal">
<div class="modal-box">
<h3>Yeni Marka Ekle</h3>
<input type="text" id="mName" placeholder="Marka Adı">
<input type="number" id="mDisc" placeholder="Alış İskontosu %" value="0">
<input type="number" id="mMarg" placeholder="Kar Marjı %" value="0">
<button class="btn btn-add" onclick="markaEkle()">Ekle</button>
<button class="btn" onclick="modalKapat()">İptal</button>
</div>
</div>
<script>
function giris(){
if(document.getElementById('user').value=='admin'&&document.getElementById('pass').value=='admin123'){
document.getElementById('login').style.display='none';
document.getElementById('admin').style.display='block';
yukle();
}else alert('Hatalı giriş!');
}
function cikis(){document.getElementById('admin').style.display='none';document.getElementById('login').style.display='flex';}
function sekme(id,btn){
document.querySelectorAll('.tabs .tab').forEach(t=>t.classList.remove('active'));
btn.classList.add('active');
['dash','marka','teklif'].forEach(x=>document.getElementById(x).style.display=x==id?'block':'none');
}
async function yukle(){
let m=await fetch('/api/markalar').then(r=>r.json());
let t=await fetch('/api/teklifler').then(r=>r.json());
document.getElementById('mCnt').textContent=m.length;
document.getElementById('tCnt').textContent=t.length;
document.getElementById('oCnt').textContent=t.filter(x=>x.status=='onaylandi').length;
document.getElementById('mList').innerHTML=m.map(x=>'<tr><td>'+x.name+'</td><td>%'+x.discount+'</td><td>%'+x.margin+'</td><td><button class="btn btn-del" onclick="markaSil('+x.id+')">Sil</button></td></tr>').join('');
document.getElementById('tList').innerHTML=t.map(x=>'<tr><td>'+x.customer+'</td><td>'+x.email+'</td><td>'+x.phone+'</td><td><span class="badge '+(x.status=='onaylandi'?'approved':'pending')+'">'+(x.status=='onaylandi'?'Onaylandı':'Bekliyor')+'</span></td><td>'+x.created_at+'</td><td>'+(x.status!='onaylandi'?'<button class="btn btn-ok" onclick="onayla('+x.id+')">Onayla</button>':'')+'</td></tr>').join('');
}
function markaModal(){document.getElementById('modal').style.display='flex';}
function modalKapat(){document.getElementById('modal').style.display='none';}
async function markaEkle(){
await fetch('/api/marka',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:document.getElementById('mName').value,discount:+document.getElementById('mDisc').value,margin:+document.getElementById('mMarg').value})});
modalKapat();yukle();
}
async function markaSil(id){if(confirm('Silmek istediğinize emin misiniz?')){await fetch('/api/marka/'+id,{method:'DELETE'});yukle();}}
async function onayla(id){await fetch('/api/teklif/'+id+'/onayla',{method:'POST'});yukle();}
</script>
</body>
</html>"""

@app.get("/", response_class=HTMLResponse)
def home():
    return HTML

@app.get("/admin", response_class=HTMLResponse)
def admin():
    return ADMIN

@app.get("/api/markalar")
def get_markalar():
    conn = sqlite3.connect("database/db.sqlite")
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM brands").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.post("/api/marka")
def add_marka(data: dict):
    conn = sqlite3.connect("database/db.sqlite")
    conn.execute("INSERT INTO brands (name,discount,margin) VALUES (?,?,?)", (data['name'], data['discount'], data['margin']))
    conn.commit()
    conn.close()
    return {"ok": True}

@app.delete("/api/marka/{id}")
def del_marka(id: int):
    conn = sqlite3.connect("database/db.sqlite")
    conn.execute("DELETE FROM brands WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return {"ok": True}

@app.get("/api/teklifler")
def get_teklifler():
    conn = sqlite3.connect("database/db.sqlite")
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM quotes ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.post("/api/teklif")
def add_teklif(customer: str = Form(...), email: str = Form(...), phone: str = Form(...)):
    conn = sqlite3.connect("database/db.sqlite")
    conn.execute("INSERT INTO quotes (customer,email,phone) VALUES (?,?,?)", (customer, email, phone))
    conn.commit()
    conn.close()
    return {"ok": True}

@app.post("/api/teklif/{id}/onayla")
def onayla_teklif(id: int):
    conn = sqlite3.connect("database/db.sqlite")
    conn.execute("UPDATE quotes SET status='onaylandi' WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return {"ok": True}
