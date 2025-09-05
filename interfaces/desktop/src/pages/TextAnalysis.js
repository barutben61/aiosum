import React, { useState } from 'react';
import { FileText, Brain, TrendingUp, Hash, Globe, Clock } from 'lucide-react';

const TextAnalysis = ({ backendStatus }) => {
  const [inputText, setInputText] = useState('');
  const [analysis, setAnalysis] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  const analyzeText = async () => {
    if (!inputText.trim() || isLoading || backendStatus !== 'connected') return;

    setIsLoading(true);
    
    try {
      const response = await fetch('http://localhost:8000/api/v1/text/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer demo_token'
        },
        body: JSON.stringify({
          text: inputText,
          language: 'auto'
        })
      });

      if (response.ok) {
        const data = await response.json();
        setAnalysis(data);
        console.log('Analysis result:', data);
      } else {
        throw new Error('Analysis failed');
      }
    } catch (error) {
      console.error('Analysis error:', error);
      alert('Analiz başarısız oldu. NLP v2 servisi çalışıyor mu?');
    } finally {
      setIsLoading(false);
    }
  };

  const getSentimentColor = (sentiment) => {
    switch (sentiment) {
      case 'positive': return { bg: '#dcfce7', color: '#166534' };
      case 'negative': return { bg: '#fee2e2', color: '#dc2626' };
            default: return { bg: '#f3f4f6', color: '#374151' };
    }
  };

  return (
    <div className="page">
      <div className="page-header">
        <h1 className="page-title">Text Analysis v2.0</h1>
        <p className="page-subtitle">Gelişmiş NLP v2 ile detaylı metin analizi</p>
      </div>

      {/* Input Section */}
      <div className="card">
        <h2 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px', display: 'flex', alignItems: 'center' }}>
          <FileText size={20} style={{ marginRight: '8px' }} />
          Metin Girişi
        </h2>
        
        <div style={{ marginBottom: '16px' }}>
          <textarea
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            placeholder="Analiz etmek istediğiniz metni buraya yazın... (NLP v2 ile gelişmiş analiz)"
            className="input textarea"
            style={{ minHeight: '120px' }}
            disabled={backendStatus !== 'connected'}
          />
        </div>

        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ fontSize: '14px', color: '#6b7280' }}>
            {inputText.length} karakter, {inputText.split(' ').filter(word => word.length > 0).length} kelime
          </div>
          
          <button
            onClick={analyzeText}
            disabled={!inputText.trim() || isLoading || backendStatus !== 'connected'}
            className="btn btn-primary"
          >
            {isLoading ? (
              <>
                <div style={{ width: '16px', height: '16px', border: '2px solid white', borderTop: '2px solid transparent', borderRadius: '50%', animation: 'spin 1s linear infinite' }} />
                NLP v2 Analiz Ediyor...
              </>
            ) : (
              <>
                <Brain size={16} />
                Gelişmiş Analiz Et
              </>
            )}
          </button>
        </div>
      </div>

      {/* Analysis Results */}
      {analysis && (
        <div>
          {/* Overview Cards */}
          <div className="card-grid">
            <div className="card">
              <div style={{ display: 'flex', alignItems: 'center', marginBottom: '8px' }}>
                <Globe size={20} style={{ marginRight: '8px', color: '#3b82f6' }} />
                <h3 style={{ fontSize: '14px', color: '#6b7280', margin: 0 }}>Dil</h3>
              </div>
              <p style={{ fontSize: '20px', fontWeight: 'bold', textTransform: 'uppercase' }}>
                {analysis.language}
              </p>
            </div>

            <div className="card">
              <div style={{ display: 'flex', alignItems: 'center', marginBottom: '8px' }}>
                <TrendingUp size={20} style={{ marginRight: '8px', color: '#10b981' }} />
                <h3 style={{ fontSize: '14px', color: '#6b7280', margin: 0 }}>Duygu (NLP v2)</h3>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <span style={{
                  padding: '4px 8px',
                  borderRadius: '12px',
                  fontSize: '12px',
                  fontWeight: '500',
                  ...getSentimentColor(analysis.sentiment)
                }}>
                  {analysis.sentiment}
                </span>
                <span style={{ fontSize: '14px', color: '#6b7280' }}>
                  {(analysis.confidence * 100).toFixed(0)}%
                </span>
              </div>
              <div style={{ fontSize: '11px', color: '#9ca3af', marginTop: '4px' }}>
                Method: {analysis.sentiment_method}
              </div>
            </div>

            <div className="card">
              <div style={{ display: 'flex', alignItems: 'center', marginBottom: '8px' }}>
                <FileText size={20} style={{ marginRight: '8px', color: '#8b5cf6' }} />
                <h3 style={{ fontSize: '14px', color: '#6b7280', margin: 0 }}>Kelime Sayısı</h3>
              </div>
              <p style={{ fontSize: '20px', fontWeight: 'bold' }}>
                {analysis.word_count}
              </p>
            </div>

            <div className="card">
              <div style={{ display: 'flex', alignItems: 'center', marginBottom: '8px' }}>
                <Clock size={20} style={{ marginRight: '8px', color: '#f59e0b' }} />
                <h3 style={{ fontSize: '14px', color: '#6b7280', margin: 0 }}>İşlem Süresi</h3>
              </div>
              <p style={{ fontSize: '20px', fontWeight: 'bold' }}>
                {analysis.processing_time.toFixed(3)}s
              </p>
            </div>
          </div>

          {/* Detailed Analysis */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '20px' }}>
            {/* Statistics */}
            <div className="card">
              <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px', display: 'flex', alignItems: 'center' }}>
                <TrendingUp size={18} style={{ marginRight: '8px' }} />
                Detaylı İstatistikler
              </h3>
              
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ color: '#6b7280' }}>Karakter Sayısı:</span>
                  <span style={{ fontWeight: '500' }}>{analysis.character_count}</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ color: '#6b7280' }}>Kelime Sayısı:</span>
                  <span style={{ fontWeight: '500' }}>{analysis.word_count}</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ color: '#6b7280' }}>Cümle Sayısı:</span>
                  <span style={{ fontWeight: '500' }}>{analysis.sentence_count}</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ color: '#6b7280' }}>Ortalama Kelime/Cümle:</span>
                  <span style={{ fontWeight: '500' }}>
                    {analysis.sentence_count > 0 ? (analysis.word_count / analysis.sentence_count).toFixed(1) : 0}
                  </span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ color: '#6b7280' }}>Embedding Mevcut:</span>
                  <span style={{ fontWeight: '500' }}>
                    {analysis.embedding_available ? '✅ Evet' : '❌ Hayır'}
                  </span>
                </div>
              </div>
            </div>

            {/* Keywords (NLP v2 feature) */}
            {analysis.keywords && analysis.keywords.length > 0 && (
              <div className="card">
                <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px', display: 'flex', alignItems: 'center' }}>
                  <Hash size={18} style={{ marginRight: '8px' }} />
                  Anahtar Kelimeler (NLP v2)
                </h3>
                
                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                  {analysis.keywords.slice(0, 8).map((keyword, index) => (
                    <div key={index} style={{ 
                      display: 'flex', 
                      justifyContent: 'space-between', 
                      alignItems: 'center',
                      padding: '8px',
                      backgroundColor: '#f9fafb',
                      borderRadius: '6px'
                    }}>
                      <span style={{ fontWeight: '500' }}>{keyword.word}</span>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <span style={{ fontSize: '12px', color: '#6b7280' }}>
                          {keyword.frequency}x
                        </span>
                        <div style={{ 
                          width: '40px', 
                          height: '4px', 
                          backgroundColor: '#e5e7eb', 
                          borderRadius: '2px',
                          overflow: 'hidden'
                        }}>
                          <div style={{ 
                            width: `${keyword.importance * 100}%`, 
                            height: '100%', 
                            backgroundColor: '#3b82f6'
                          }} />
                        </div>
                        <span style={{ fontSize: '11px', color: '#9ca3af' }}>
                          {(keyword.importance * 100).toFixed(0)}%
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Entities (NLP v2 feature) */}
          {analysis.entities && analysis.entities.length > 0 && (
            <div className="card">
              <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px', display: 'flex', alignItems: 'center' }}>
                <Hash size={18} style={{ marginRight: '8px' }} />
                Varlıklar (NLP v2)
              </h3>
              
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                {analysis.entities.map((entity, index) => (
                  <div key={index} style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px',
                    padding: '6px 12px',
                    backgroundColor: '#eff6ff',
                    border: '1px solid #dbeafe',
                    borderRadius: '16px',
                    fontSize: '14px'
                  }}>
                    <span style={{ fontWeight: '500' }}>{entity.text}</span>
                    <span style={{
                      fontSize: '11px',
                      padding: '2px 6px',
                      backgroundColor: '#3b82f6',
                      color: 'white',
                      borderRadius: '8px'
                    }}>
                      {entity.type}
                    </span>
                    <span style={{ fontSize: '10px', color: '#6b7280' }}>
                      {(entity.confidence * 100).toFixed(0)}%
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Backend Status Warning */}
      {backendStatus !== 'connected' && (
        <div className="card">
          <div style={{ 
            padding: '16px', 
            backgroundColor: '#fef3c7', 
            border: '1px solid #f59e0b', 
            borderRadius: '8px',
            color: '#92400e'
          }}>
            ⚠️ Backend bağlantısı yok. NLP v2 servisi çalışmıyor. Gelişmiş analiz özellikleri kullanılamıyor.
          </div>
        </div>
      )}
    </div>
  );
};

export default TextAnalysis;
