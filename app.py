from flask import Flask, render_template, request, redirect, url_for, session, send_file, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import io
import json
import requests
import os
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet

# ==================== GOOGLE GEMINI ====================
import google.generativeai as genai
from google.generativeai.types import GenerationConfig

app = Flask(__name__)
app.config['SECRET_KEY'] = 'zenith_key_2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///zenith.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100))
    empresa = db.Column(db.String(100))
    localidade = db.Column(db.String(100))
    cnpj = db.Column(db.String(20), unique=True)
    senha = db.Column(db.String(200))
    ultimo_relatorio = db.Column(db.Text, nullable=True)
    logo_path = db.Column(db.String(200), nullable=True)

with app.app_context():
    db.create_all()

# ==================== CHAVES ====================
GEMINI_API_KEY = ""   # ← sua nova chave
SERPAPI_KEY    = ""

# ==================== BUSCA SERPAPI ====================
def buscar_resultados_serpapi(empresa, cnpj, localidade):
    loc = f", {localidade}" if localidade else ""
    base_query = f"{empresa} {cnpj}{loc}"

    queries = [
        f"{base_query} reclame aqui OR reclamações OR nota",
        f"{base_query} site:reclameaqui.com.br",
        f"{base_query} notícia OR escândalo OR processo OR falência",
        f"{base_query} avaliação OR review OR BBB OR google reviews",
        f"{cnpj} reputação OR problema OR corrupção",
        f"{empresa} {cnpj} marketing OR lançamento OR produto OR cliente"
    ]

    todos_resultados = {"organic": [], "news": [], "related_searches": []}

    for q in queries:
        params = {
            "engine": "google",
            "q": q,
            "api_key": SERPAPI_KEY,
            "gl": "br",
            "hl": "pt-BR",
            "num": 20,
        }
        try:
            resp = requests.get("https://serpapi.com/search", params=params, timeout=15)
            resp.raise_for_status()
            data = resp.json()
            todos_resultados["organic"].extend(data.get("organic_results", []))
            todos_resultados["news"].extend(data.get("news_results", []))
        except:
            continue
    return todos_resultados

# ==================== ANÁLISE COM GEMINI (com why_pay_text) ====================
def analisar_reputacao_ia(empresa, cnpj, localidade):
    search_data = buscar_resultados_serpapi(empresa, cnpj, localidade)
    genai.configure(api_key=GEMINI_API_KEY)

    prompt = f"""
Dados reais do Google sobre "{empresa}" (CNPJ {cnpj}) em {localidade or 'Brasil'}:
{json.dumps(search_data, ensure_ascii=False, indent=2)[:22000]}

Atue como consultor de crise corporativa E especialista em crescimento de vendas de produtos.
Analise reclamações, notícias, reviews e tendências.

**IMPORTANTE:** Esta empresa vende produtos físicos ou digitais. Além de melhorar a reputação, dê ideias práticas de:
- Novos lançamentos de produtos
- Relançamento de produtos antigos que já foram sucesso no passado
- Estratégias concretas para aumentar as vendas

Retorne APENAS JSON válido EXATO (sem texto extra):

{{
  "diagnostic_text": "Parecer principal realista (300-600 palavras)",
  "pie_chart_labels": ["array de categorias de reclamações"],
  "pie_chart_values": [números inteiros],
  "pie_chart_explanation": "explicação do gráfico de pizza",
  "bar_chart_labels": ["Ano 1", "Ano 2", "Ano 3", "Ano 4", "Ano 5"],
  "bar_chart_values": [0-100 em % de degradação projetada],
  "bar_chart_explanation": "por que a reputação vai piorar se nada mudar",
  "why_pay_text": "Texto curto, persuasivo e personalizado explicando por que vale a pena pagar R$ 29,90 pelo PDF completo desta empresa específica",
  "pdf_content": {{
    "introducao": "texto...",
    "solucoes_internas": "texto...",
    "solucoes_externas": "texto...",
    "solucoes_radicais": "texto...",
    "solucoes_longo_prazo": "texto...",

    "ideias_novos_lancamentos": "3 a 5 ideias concretas de novos produtos que a empresa pode lançar (com justificativa)",
    "relancamentos_sucesso_passado": "Ideias de produtos antigos que deram certo e podem ser relançados (com estratégia)",
    "estrategias_aumento_vendas": "Estratégias práticas e acionáveis para aumentar as vendas (marketing, precificação, canais, bundles, etc.)"
  }}
}}
"""
    try:
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            generation_config=GenerationConfig(
                temperature=0.35,
                response_mime_type="application/json"
            )
        )
        response = model.generate_content(prompt)
        text = response.text.strip()
        if text.startswith("```json"):
            text = text.split("```json", 1)[1].rsplit("```", 1)[0].strip()
        return json.loads(text)
    except Exception as e:
        print("ERRO GEMINI:", str(e))
        return {
            "diagnostic_text": "Erro temporário na IA.",
            "why_pay_text": "O PDF completo contém soluções detalhadas, ideias de novos produtos e estratégias exclusivas para sua empresa.",
            "pdf_content": {}
        }

# ==================== ROTAS ====================
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        empresa = request.form.get('empresa', '').strip()
        localidade = request.form.get('localidade', '').strip()
        cnpj = request.form.get('cnpj', '').strip()
        senha = request.form.get('senha', '')

        if not all([empresa, cnpj, senha]):
            flash("Preencha todos os campos obrigatórios.")
            return render_template('login.html')

        logo_file = request.files.get('logo')
        logo_path_db = None

        if logo_file and logo_file.filename:
            upload_folder = os.path.join(app.static_folder, 'images', 'empresas')
            os.makedirs(upload_folder, exist_ok=True)
            filename = secure_filename(f"{cnpj}.png")
            full_path = os.path.join(upload_folder, filename)
            logo_file.save(full_path)
            logo_path_db = f"images/empresas/{filename}"

        user = User.query.filter_by(cnpj=cnpj).first()

        if not user:
            user = User(
                nome=nome,
                empresa=empresa,
                localidade=localidade,
                cnpj=cnpj,
                senha=generate_password_hash(senha),
                logo_path=logo_path_db
            )
            db.session.add(user)
        else:
            if logo_path_db:
                user.logo_path = logo_path_db

        db.session.commit()

        if check_password_hash(user.senha, senha):
            session['user_id'] = user.id
            session['empresa'] = user.empresa
            session['cnpj'] = user.cnpj
            session['localidade'] = user.localidade
            return redirect(url_for('dashboard'))

        flash("CNPJ ou senha incorretos.")

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = User.query.get(session['user_id'])
    dados = analisar_reputacao_ia(session['empresa'], session['cnpj'], session.get('localidade', ''))

    user.ultimo_relatorio = json.dumps(dados.get("pdf_content", {}))
    db.session.commit()

    return render_template('dashboard.html',
                           empresa=session.get('empresa', 'Empresa'),
                           diagnostic_text=dados.get("diagnostic_text", "Sem dados no momento."),
                           pie_labels=json.dumps(dados.get("pie_chart_labels", [])),
                           pie_values=json.dumps(dados.get("pie_chart_values", [])),
                           pie_explanation=dados.get("pie_chart_explanation", ""),
                           bar_labels=json.dumps(dados.get("bar_chart_labels", [])),
                           bar_values=json.dumps(dados.get("bar_chart_values", [])),
                           bar_explanation=dados.get("bar_chart_explanation", ""),
                           why_pay_text=dados.get("why_pay_text", "O PDF completo contém um plano de ação estratégico com soluções práticas e ideias de crescimento para sua empresa."))

@app.route('/download_pdf')
def download_pdf():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = User.query.get(session['user_id'])
    pdf_content = json.loads(user.ultimo_relatorio or '{}')

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()

    story = []
    story.append(Paragraph(f"PLANO DE AÇÃO - {user.empresa}", styles['Title']))
    story.append(Spacer(1, 20))

    for key, value in pdf_content.items():
        titulo = key.replace("_", " ").title()
        story.append(Paragraph(titulo, styles['Heading2']))
        story.append(Paragraph(value.replace('\n', '<br/>'), styles['Normal']))
        story.append(Spacer(1, 15))

    doc.build(story)
    buffer.seek(0)

    return send_file(buffer, as_attachment=True, download_name=f"Plano_{user.empresa}.pdf", mimetype='application/pdf')

    return send_file(buffer, as_attachment=True,
                     download_name=f"Plano_{user.empresa}.pdf",
                     mimetype='application/pdf')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)