import os
import requests
import time
from django.shortcuts import render, redirect
from django.conf import settings
from .forms import StockForm
import matplotlib
matplotlib.use('Agg')  # avoid GUI warning
import matplotlib.pyplot as plt
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from datetime import datetime, timedelta


analyzer = SentimentIntensityAnalyzer()


def fetch_news_articles(query, api_key):
    """Fetch live stock-related news from NewsAPI"""
    url = 'https://newsapi.org/v2/everything'
    params = {
        'q': query,
        'pageSize': 10,
        'sortBy': 'relevancy',
        'language': 'en',
        'apiKey': api_key
    }
    try:
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        data = r.json()
        articles = data.get('articles', [])
        return [
            (a.get('title', '') + '. ' + (a.get('description') or ''))
            for a in articles if a.get('title')
        ]
    except Exception as e:
        print("Error fetching news:", e)
        return []




def analyze_texts(texts):
    scores, results = [], []
    for t in texts:
        s = analyzer.polarity_scores(t)
        scores.append(s['compound'])
        results.append({'text': t, 'score': s['compound']})
    return scores, results


# def save_chart(scores, symbol):
#     timestamp = int(time.time())
#     fname = f"{symbol}_{timestamp}.png"
#     filepath = os.path.join(settings.MEDIA_ROOT, fname)
#     os.makedirs(settings.MEDIA_ROOT, exist_ok=True)

#     plt.figure(figsize=(6, 4))
#     plt.hist(scores, bins=10)
#     plt.title(f"Sentiment Distribution for {symbol}")
#     plt.xlabel("Sentiment Score")
#     plt.ylabel("Frequency")
#     plt.tight_layout()
#     plt.savefig(filepath)
#     plt.close()

#     return settings.MEDIA_URL + fname
def save_chart(scores, symbol):
    positive = sum(1 for s in scores if s > 0.05)
    neutral = sum(1 for s in scores if -0.05 <= s <= 0.05)
    negative = sum(1 for s in scores if s < -0.05)

    timestamp = int(time.time())
    fname = f"{symbol}_{timestamp}.png"
    filepath = os.path.join(settings.MEDIA_ROOT, fname)

    plt.figure(figsize=(6, 4))
    categories = ['Positive', 'Neutral', 'Negative']
    values = [positive, neutral, negative]

    colors = ['#00ff88', '#bbbbbb', '#ff5555']  # green, grey, red

    plt.bar(categories, values, color=colors)
    plt.title(f"Sentiment Summary for {symbol}")
    plt.ylabel("Number of Articles")
    plt.tight_layout()
    plt.savefig(filepath)
    plt.close()

    return settings.MEDIA_URL + fname



def index(request):
    """Renders the home page and handles stock form submission"""
    if request.method == 'POST':
        form = StockForm(request.POST)
        if form.is_valid():
            symbol = form.cleaned_data['symbol']
             

            api_key = getattr(settings, 'NEWSAPI_KEY', '')

            
            

            articles = fetch_news_articles(symbol, api_key)

            if not articles:
                return render(request, 'sentiment_app/index.html', {
                    'form': form,
                    'error': 'No news articles found. Check your network  or try another stock.'
                })

            # Analyze
            scores, results = analyze_texts(articles)
            avg_score = sum(scores) / len(scores)
            overall = (
                'Positive' if avg_score > 0.05 else
                'Negative' if avg_score < -0.05 else
                'Neutral'
            )
            chart = save_chart(scores, symbol)

            # Save data to session so we can access it in result view
            request.session['result_data'] = {
                'symbol': symbol,
                'results': results,
                'avg_score': round(avg_score, 3),
                'overall': overall,
                'chart': chart,
            }
            return redirect('sentiment_app:result')
    else:
        form = StockForm()
    return render(request, 'sentiment_app/index.html', {'form': form})


def result(request):
    """Renders result page using data stored in session"""
    data = request.session.get('result_data')

    if not data:
        return redirect('sentiment_app:index')
    return render(request, 'sentiment_app/result.html', data)

