from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

def generate_pdf_report(company_name):
    # Coloque os imports AQUI DENTRO, recuados!
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas

    reports_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../static/reports')
    os.makedirs(reports_dir, exist_ok=True)

    filepath = os.path.join(reports_dir, f'Zenith_Report_{company_name}.pdf')

    c = canvas.Canvas(filepath, pagesize=letter)
    c.setFont("Helvetica-Bold", 24)
    # Cores Zenith: Azul escuro para o texto principal, ou Preto com detalhes Dourados
    c.setFillColorRGB(0.04, 0.11, 0.20) # #0B1B32 aproximado
    c.drawString(100, 700, f"Relatório Estratégico de Reputação: {company_name}")

    c.setFont("Helvetica", 12)
    c.setFillColorRGB(0, 0, 0)
    c.drawString(100, 650, "Análise Profunda Baseada em IA:")
    c.drawString(100, 630, "- Vulnerabilidades estruturais identificadas em redes de bate-papo.")
    c.drawString(100, 610, "- Plano de ação de 90 dias para mitigação de riscos de imagem.")
    c.drawString(100, 590, "- Análise de sentimento comparativa com concorrentes diretos.")

    c.setFillColorRGB(0.78, 0.63, 0.31) # Dourado Zenith
    c.drawString(100, 500, "Zenith Report - Inteligência Corporativa")

    c.save()
    return filepath