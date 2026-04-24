from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import nltk

nltk.download('vader_lexicon', quiet=True)

def analyze_sentiment(texts):
    analyzer = SentimentIntensityAnalyzer()
    sentiments = []
    for text in texts:
        score = analyzer.polarity_scores(text)
        sentiments.append(score)
    # Média simplificada
    avg_compound = sum(s['compound'] for s in sentiments) / len(sentiments) if sentiments else 0
    return {
        'average_sentiment': 'Positivo' if avg_compound > 0.05 else 'Negativo' if avg_compound < -0.05 else 'Neutro',
        'details': sentiments
    }