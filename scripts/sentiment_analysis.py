def analyze_reputation(mentions):
    # Lógica simplificada de contagem
    positive = sum(1 for m in mentions if m['sentiment'] == 'positive')
    negative = sum(1 for m in mentions if m['sentiment'] == 'negative')
    neutral = sum(1 for m in mentions if m['sentiment'] == 'neutral')
    
    total = len(mentions)
    return {
        "score": (positive / total) * 100 if total > 0 else 0,
        "positive": positive,
        "negative": negative,
        "neutral": neutral
    }

def get_ai_solutions(company_name, analysis_data):
    # Aqui você conectaria a API do Google Gemini ou OpenAI.
    # Exemplo de resposta baseada nos dados analisados:
    if analysis_data['negative'] > 0:
        return "Notamos reclamações sobre estabilidade de sistemas. Recomendamos reforçar a infraestrutura de TI e criar um canal transparente de comunicação de incidentes."
    return "A reputação está sólida. O próximo passo é engajar os promotores da marca com campanhas de fidelização."