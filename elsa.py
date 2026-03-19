from flask import Flask, render_template_string, request, redirect, url_for, session, flash, send_file
from flask_sqlalchemy import SQLAlchemy
from fpdf import FPDF
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "elsa_key_final_2026_premium"

# Database Setup
db_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'tabungan_elsa_full.db')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- MODELS ---
class Member(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100), unique=True, nullable=False)
    transaksi = db.relationship('Transaksi', backref='owner', lazy=True, cascade="all, delete")

class Transaksi(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey('member.id'), nullable=False)
    jenis = db.Column(db.String(10))
    jumlah = db.Column(db.Float, nullable=False)
    tgl = db.Column(db.String(50))
    bulan = db.Column(db.String(10))

with app.app_context():
    db.create_all()
    if not Member.query.first():
        names = ["DELVIN", "MATEK", "RAMDAN", "WAHYU", "GUNTUR", "SANDI", "KAYUT", "IBUY", "ERI", "ALIM"]
        for n in names: db.session.add(Member(nama=n.upper()))
        db.session.commit()

# --- FUNGSI PDF LEGAL ---
def buat_pdf_laporan(members, saldos, total_group):
    pdf = FPDF(orientation='P', unit='mm', format='Legal')
    pdf.add_page()
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, 'LAPORAN BULANAN TABUNGAN ELSA GROUP', 0, 1, 'C')
    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 7, f'Dicetak: {datetime.now().strftime("%d-%m-%Y %H:%M")}', 0, 1, 'C')
    pdf.ln(10)
    pdf.set_fill_color(44, 62, 80); pdf.set_text_color(255); pdf.set_font('Arial', 'B', 12)
    pdf.cell(15, 10, 'No', 1, 0, 'C', True)
    pdf.cell(90, 10, 'Nama Member', 1, 0, 'C', True)
    pdf.cell(80, 10, 'Saldo Akhir', 1, 1, 'C', True)
    pdf.set_text_color(0); pdf.set_font('Arial', '', 12)
    for i, m in enumerate(members, 1):
        pdf.cell(15, 10, str(i), 1, 0, 'C')
        pdf.cell(90, 10, m.nama, 1, 0, 'L')
        pdf.cell(80, 10, f'Rp {saldos[m.id]:,.0f}', 1, 1, 'R')
    pdf.set_font('Arial', 'B', 12); pdf.set_fill_color(233, 236, 239)
    pdf.cell(105, 10, 'TOTAL SALDO KESELURUHAN', 1, 0, 'R', True)
    pdf.cell(80, 10, f'Rp {total_group:,.0f}', 1, 1, 'R', True)
    pdf.ln(20)
    pdf.set_font('Arial', '', 11)
    pdf.cell(60, 5, 'Bendahara,', 0, 0, 'C'); pdf.cell(60, 5, 'Pengecekan,', 0, 0, 'C'); pdf.cell(60, 5, 'Manajemen,', 0, 1, 'C')
    pdf.ln(15)
    pdf.cell(60, 5, 'YASA', 0, 0, 'C'); pdf.cell(60, 5, 'SALIM', 0, 0, 'C'); pdf.cell(60, 5, 'BERIL', 0, 1, 'C')
    path_pdf = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'Laporan_ELSA.pdf')
    pdf.output(path_pdf)
    return path_pdf

# --- LOGIN PREMUM TEMPLATE ---
html_login = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login ELSA GROUP</title>
    <style>
        body { background: #1a1a2e; font-family: 'Segoe UI', sans-serif; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .login-card { background: #16213e; padding: 40px; border-radius: 20px; box-shadow: 0 15px 35px rgba(0,0,0,0.5); width: 320px; text-align: center; border: 1px solid #0f3460; }
        .logo-box { width: 80px; height: 80px; background: #e94560; margin: 0 auto 20px; border-radius: 50%; display: flex; justify-content: center; align-items: center; font-weight: bold; font-size: 24px; color: white; box-shadow: 0 0 20px rgba(233, 69, 96, 0.5); }
        h2 { color: #fff; margin-bottom: 30px; letter-spacing: 2px; font-weight: 300; }
        input { width: 100%; padding: 12px; margin-bottom: 20px; background: #0f3460; border: none; border-radius: 8px; color: white; box-sizing: border-box; }
        input:focus { outline: 2px solid #e94560; }
        button { width: 100%; padding: 12px; background: #e94560; border: none; border-radius: 8px; color: white; font-weight: bold; cursor: pointer; transition: 0.3s; }
        button:hover { background: #cf3a52; transform: translateY(-2px); }
        .footer-text { color: #533483; font-size: 10px; margin-top: 20px; text-transform: uppercase; }
    </style>
</head>
<body>
    <div class="login-card">
        <div class="logo-box">EG</div>
        <h2>ELSA GROUP</h2>
        <form method="POST">
            <input type="text" name="user" placeholder="Username Admin" required>
            <input type="password" name="pass" placeholder="Password" required>
            <button type="submit">MASUK KE DASHBOARD</button>
        </form>
        <div class="footer-text">Bendahara: Yasa | Salim | Beril</div>
        {% with m = get_flashed_messages() %}{% if m %}<p style="color:#ff4d4d; font-size:12px; margin-top:15px;">{{ m[0] }}</p>{% endif %}{% endwith %}
    </div>
</body>
</html>
"""

# --- DASHBOARD TEMPLATE ---
html_dashboard = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ELSA GROUP</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { background-color: #f0f2f5; padding: 10px; font-size: 13px; }
        .header-elsa { background: linear-gradient(135deg, #1a1a2e, #16213e); color: white; padding: 15px; border-radius: 15px; margin-bottom: 15px; }
        .card-custom { border: none; border-radius: 15px; box-shadow: 0 4px 10px rgba(0,0,0,0.05); margin-bottom: 15px; }
        .btn-logout { background: transparent; border: 1px solid #e94560; color: #e94560; font-size: 10px; }
    </style>
</head>
<body>
    <div class="container-fluid">
        <div class="header-elsa text-center">
            <h3>ELSA GROUP</h3>
            <div class="row mt-2" style="font-size: 10px; opacity: 0.7;">
                <div class="col-4">YASA</div><div class="col-4">SALIM</div><div class="col-4">BERIL</div>
            </div>
            <a href="/logout" class="btn btn-logout btn-sm mt-2">LOGOUT</a>
        </div>

        <div class="row g-2 mb-3 text-center">
            <div class="col-6"><div class="card p-3 bg-white card-custom">
                <small class="text-muted">KAS GRUP</small><h4 class="text-primary">Rp {{ "{:,.0f}".format(total_group) }}</h4>
            </div></div>
            <div class="col-6"><div class="card p-3 card-custom">
                <a href="/laporan_pdf" class="btn btn-success btn-sm w-100 py-2">CETAK PDF (LEGAL)</a>
            </div></div>
        </div>

        <div class="card p-3 card-custom">
            <canvas id="myChart" style="height:200px;"></canvas>
        </div>

        <div class="row g-2">
            <div class="col-md-5"><div class="card p-3 card-custom">
                <h6>Input Transaksi</h6>
                <form action="/transaksi" method="POST">
                    <select name="member_id" class="form-select mb-2">
                        {% for m in members %}<option value="{{ m.id }}">{{ m.nama }}</option>{% endfor %}
                    </select>
                    <select name="jenis" class="form-select mb-2">
                        <option value="Nabung">Nabung (+)</option><option value="Tarik">Tarik (-)</option>
                    </select>
                    <input type="number" name="jumlah" class="form-control mb-2" placeholder="Nominal" required>
                    <button class="btn btn-primary w-100">Simpan</button>
                </form>
            </div></div>
            <div class="col-md-7"><div class="card p-3 card-custom" style="max-height: 250px; overflow-y:auto;">
                <h6>Saldo Member</h6>
                <table class="table table-sm">
                    <thead><tr><th>Nama</th><th class="text-end">Saldo</th></tr></thead>
                    <tbody>
                        {% for m in members %}<tr><td>{{ m.nama }}</td><td class="text-end text-success">Rp {{ "{:,.0f}".format(saldos[m.id]) }}</td></tr>{% endfor %}
                    </tbody>
                </table>
            </div></div>
        </div>
    </div>
    <script>
        new Chart(document.getElementById('myChart'), {
            type: 'bar',
            data: {
                labels: ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'],
                datasets: [{
                    label: 'Tabungan', data: {{ graph_data|tojson }}, backgroundColor: '#e94560'
                }]
            }
        });
    </script>
</body>
</html>
"""

# --- LOGIKA ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form['user'] == 'adminelsa' and request.form['pass'] == 'elsa123':
            session['logged_in'] = True; return redirect('/')
        else: flash("Username atau Password Salah!")
    return render_template_string(html_login)

@app.route('/logout')
def logout(): session.pop('logged_in', None); return redirect('/login')

@app.route('/')
def index():
    if not session.get('logged_in'): return redirect('/login')
    members = Member.query.all(); saldos = {}; total_group = 0; graph_data = [0]*12
    for m in members:
        n = db.session.query(db.func.sum(Transaksi.jumlah)).filter_by(member_id=m.id, jenis='Nabung').scalar() or 0
        t = db.session.query(db.func.sum(Transaksi.jumlah)).filter_by(member_id=m.id, jenis='Tarik').scalar() or 0
        saldos[m.id] = n - t; total_group += saldos[m.id]
    for b in range(1, 13):
        graph_data[b-1] = db.session.query(db.func.sum(Transaksi.jumlah)).filter_by(jenis='Nabung', bulan=f"{b:02d}").scalar() or 0
    return render_template_string(html_dashboard, members=members, saldos=saldos, total_group=total_group, graph_data=graph_data)

@app.route('/transaksi', methods=['POST'])
def transaksi():
    m_id = request.form.get('member_id'); jenis = request.form.get('jenis'); jumlah = float(request.form.get('jumlah'))
    now = datetime.now(); tgl = now.strftime("%d/%m/%Y %H:%M"); bulan = now.strftime("%m")
    db.session.add(Transaksi(member_id=m_id, jenis=jenis, jumlah=jumlah, tgl=tgl, bulan=bulan)); db.session.commit()
    m = Member.query.get(m_id)
    return f'<div style="border:2px dashed #000;padding:20px;text-align:center;width:250px;font-family:monospace;"><h3>ELSA GROUP</h3><hr><p align="left">TGL: {tgl}<br>NAMA: {m.nama}<br>JENIS: {jenis.upper()}<br>JUMLAH: Rp {jumlah:,.0f}</p><hr><a href="/">[ KEMBALI ]</a></div>'

@app.route('/laporan_pdf')
def laporan_pdf():
    if not session.get('logged_in'): return redirect('/login')
    members = Member.query.all(); saldos = {}; total_group = 0
    for m in members:
        n = db.session.query(db.func.sum(Transaksi.jumlah)).filter_by(member_id=m.id, jenis='Nabung').scalar() or 0
        t = db.session.query(db.func.sum(Transaksi.jumlah)).filter_by(member_id=m.id, jenis='Tarik').scalar() or 0
        saldos[m.id] = n - t; total_group += saldos[m.id]
    path = buat_pdf_laporan(members, saldos, total_group)
    return send_file(path, as_attachment=True)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)