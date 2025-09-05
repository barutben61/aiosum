import React, { useState, useEffect, useRef } from 'react';
import { Send, Bot, User, Mic, MicOff, Volume2, VolumeX } from 'lucide-react';

const Chat = ({ backendStatus }) => {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [selectedModel, setSelectedModel] = useState('rule-based');
  const [availableModels, setAvailableModels] = useState(['rule-based']);
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const messagesEndRef = useRef(null);
  const recognitionRef = useRef(null);

  useEffect(() => {
    loadAvailableModels();
    setMessages([{
      id: 1,
      type: 'ai',
      content: 'Merhaba! Ben EyayOS AI asistanınız v2.0. Mikrofon ile konuşabilir, sesli yanıt alabilirsiniz!',
      timestamp: new Date(),
                model: 'system'
    }]);
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const loadAvailableModels = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/chat/models');
      if (response.ok) {
        const data = await response.json();
        setAvailableModels(data.available_models || ['rule-based']);
        if (data.available_models && data.available_models.length > 0) {
          setSelectedModel(data.available_models[0]);
        }
      }
    } catch (error) {
      console.error('Failed to load models:', error);
      setAvailableModels(['rule-based']);
      setSelectedModel('rule-based');
    }
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  // Speech Recognition (STT)
  const startListening = () => {
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
      alert('Tarayıcınız ses tanımayı desteklemiyor');
      return;
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    recognitionRef.current = new SpeechRecognition();

    recognitionRef.current.continuous = false;
    recognitionRef.current.interimResults = false;
    recognitionRef.current.lang = 'tr-TR';

    recognitionRef.current.onstart = () => {
      setIsListening(true);
    };

    recognitionRef.current.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      setInputMessage(transcript);
      sendMessage(transcript); // Otomatik gönder
    };

    recognitionRef.current.onend = () => {
      setIsListening(false);
    };

    recognitionRef.current.onerror = (event) => {
      console.error('Speech recognition error:', event.error);
      setIsListening(false);
    };

    recognitionRef.current.start();
  };

  const stopListening = () => {
    if (recognitionRef.current) {
      recognitionRef.current.stop();
    }
  };

  // Text to Speech (TTS)
  const speakText = (text) => {
    if (!('speechSynthesis' in window)) {
      alert('Tarayıcınız ses sentezini desteklemiyor');
      return;
    }

    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = 'tr-TR';
    utterance.rate = 0.9;
    utterance.pitch = 1;

    utterance.onstart = () => setIsSpeaking(true);
    utterance.onend = () => setIsSpeaking(false);
    utterance.onerror = () => setIsSpeaking(false);

    window.speechSynthesis.speak(utterance);
  };

  const stopSpeaking = () => {
    window.speechSynthesis.cancel();
    setIsSpeaking(false);
  };

  const sendMessage = async (messageToSend) => {
    const message = messageToSend ?? inputMessage;
    if (!message.trim() || isLoading || backendStatus !== 'connected') return;

    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: message,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      const response = await fetch('http://localhost:8000/api/v1/chat/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer demo_token'
        },
        body: JSON.stringify({
          message: message,
          conversation_id: 'desktop-chat-v2',
          preferred_model: selectedModel
        })
      });

      if (response.ok) {
        const data = await response.json();
        console.log('AI response:', data);

        const aiMessage = {
          id: Date.now() + 1,
          type: 'ai',
          content: data.response,
          timestamp: new Date(),
          model: data.model_used,
          processingTime: data.processing_time,
          language: data.language,
          sentiment: data.sentiment,
          contextLength: data.context_length
        };

        setMessages(prev => [...prev, aiMessage]);

        // Otomatik sesli okuma
        setTimeout(() => speakText(data.response), 500);

      } else {
        throw new Error('Failed to get response');
      }
    } catch (error) {
      console.error('Chat error:', error);

      const errorMessage = {
        id: Date.now() + 1,
        type: 'error',
        content: 'NLP servisi yanıt veremedi. Servis çalışıyor mu kontrol edin.',
        timestamp: new Date()
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: 'calc(100vh - 60px)' }}>
    {/* Header */}
    <div style={{
      padding: '20px',
      borderBottom: '1px solid #e5e7eb',
      background: 'white',
      display: 'flex',
      justifyContent: 'space-between',
      alignItems: 'center'
    }}>
    <div style={{ display: 'flex', alignItems: 'center' }}>
    <Bot size={24} style={{ marginRight: '12px', color: '#3b82f6' }} />
    <div>
    <h2 style={{ fontSize: '18px', fontWeight: '600', margin: 0 }}>
    🎤 AI Chat v2.0 + TTS/STT
    </h2>
    <p style={{ fontSize: '14px', color: '#6b7280', margin: 0 }}>
    Backend: {backendStatus === 'connected' ? '✅ Connected' : '❌ Disconnected'}
    </p>
    </div>
    </div>

    {/* Model Selector */}
    <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
    <label style={{ fontSize: '14px', color: '#6b7280' }}>AI Model:</label>
    <select
    value={selectedModel}
    onChange={(e) => setSelectedModel(e.target.value)}
    style={{
      padding: '6px 12px',
      border: '1px solid #d1d5db',
      borderRadius: '6px',
      fontSize: '14px',
      background: 'white',
      minWidth: '150px'
    }}
    >
    {availableModels.map(model => (
      <option key={model} value={model}>
      {model === 'auto' ? '🤖 Otomatik' :
        model === 'openai-gpt-3.5' ? '🧠 OpenAI GPT-3.5' :
        model === 'local-dialogpt' ? '💻 Local DialoGPT' :
        model === 'rule-based' ? '📋 Kural Tabanlı' : model}
        </option>
    ))}
    </select>
    </div>
    </div>

    {/* Messages */}
    <div style={{
      flex: 1,
      overflowY: 'auto',
      padding: '20px',
      display: 'flex',
      flexDirection: 'column',
      gap: '16px'
    }}>
    {messages.map(message => (
      <div key={message.id} style={{
        display: 'flex',
        justifyContent: message.type === 'user' ? 'flex-end' : 'flex-start'
      }}>
      <div style={{
        maxWidth: '70%',
        padding: '12px 16px',
        borderRadius: '18px',
        backgroundColor: message.type === 'user' ? '#3b82f6' :
        message.type === 'error' ? '#fee2e2' : '#f3f4f6',
        color: message.type === 'user' ?
        'white' :
        message.type === 'error' ? '#dc2626' : '#1f2937',
        border: message.type === 'error' ? '1px solid #fecaca' : 'none'
      }}>
      {/* Header */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        marginBottom: '4px',
        fontSize: '12px',
        opacity: 0.8,
        gap: '4px'
      }}>
      {message.type === 'user' ? <User size={12} /> : <Bot size={12} />}
      <span>{message.type === 'user' ? 'Siz' : 'EyayOS'}</span>
      <span>{message.timestamp.toLocaleTimeString()}</span>

      {/* TTS button for AI messages */}
      {message.type === 'ai' && message.model !== 'system' && (
        <button
        onClick={() => speakText(message.content)}
        style={{
          background: 'none',
          border: 'none',
          color: 'inherit',
          cursor: 'pointer',
          opacity: 0.7,
          marginLeft: '8px'
        }}
        title="Sesli oku"
        >
        <Volume2 size={12} />
        </button>
      )}
      </div>

      {/* Content */}
      <div style={{ whiteSpace: 'pre-wrap', lineHeight: '1.4' }}>
      {message.content}
      </div>

      {/* Metadata */}
      {message.model && message.model !== 'system' && (
        <div style={{
          marginTop: '8px',
          paddingTop: '8px',
          borderTop: '1px solid rgba(0,0,0,0.1)',
                                                       fontSize: '11px',
                                                       opacity: 0.7
        }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '2px' }}>
        <span>🤖 {message.model}</span>
        <span>⏱️ {message.processingTime?.toFixed(2)}s</span>
        </div>
        {message.language && (
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '2px' }}>
          <span>🌍 {message.language.toUpperCase()}</span>
          <span>💬 Context: {message.contextLength}</span>
          </div>
        )}
        {message.sentiment && (
          <div>
          😊 {message.sentiment.sentiment} ({(message.sentiment.confidence * 100).toFixed(0)}%)
          </div>
        )}
        </div>
      )}
      </div>
      </div>
    ))}

    {/* Loading */}
    {isLoading && (
      <div style={{ display: 'flex', justifyContent: 'flex-start' }}>
      <div style={{
        backgroundColor: '#f3f4f6',
        borderRadius: '18px',
        padding: '12px 16px'
      }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
      <Bot size={12} />
      <span>AI düşünüyor...</span>
      <div style={{ display: 'flex', gap: '2px' }}>
      {[0, 1, 2].map(i => (
        <div key={i} style={{
          width: '4px',
          height: '4px',
          backgroundColor: '#9ca3af',
          borderRadius: '50%',
          animation: `bounce 1.4s infinite ease-in-out ${i * 0.16}s`
        }} />
      ))}
      </div>
      </div>
      </div>
      </div>
    )}

    <div ref={messagesEndRef} />
    </div>

    {/* Input Area */}
    <div style={{
      padding: '20px',
      borderTop: '1px solid #e5e7eb',
      background: 'white'
    }}>
    {backendStatus !== 'connected' && (
      <div style={{
        marginBottom: '12px',
        padding: '12px',
        backgroundColor: '#fef3c7',
        border: '1px solid #f59e0b',
        borderRadius: '8px',
        fontSize: '14px',
        color: '#92400e'
      }}>
      ⚠️ Backend bağlantısı yok. NLP v2 servisi çalışmıyor.
      </div>
    )}

    <div style={{ display: 'flex', gap: '8px', alignItems: 'flex-end' }}>
    {/* STT Button */}
    <button
    onClick={isListening ? stopListening : startListening}
    style={{
      width: '44px',
      height: '44px',
      borderRadius: '50%',
      border: 'none',
      backgroundColor: isListening ? '#ef4444' : '#10b981',
      color: 'white',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      cursor: 'pointer',
      transition: 'all 0.2s'
    }}
    title={isListening ? 'Dinlemeyi durdur' : 'Mikrofon ile konuş'}
    disabled={backendStatus !== 'connected'}
    >
    {isListening ? <MicOff size={20} /> : <Mic size={20} />}
    </button>

    {/* Text Input */}
    <textarea
    value={inputMessage}
    onChange={(e) => setInputMessage(e.target.value)}
    onKeyPress={handleKeyPress}
    placeholder={isListening ? "🎤 Dinleniyor..." : "Mesajınızı yazın veya mikrofonu kullanın..."}
    style={{
      flex: 1,
      padding: '12px 16px',
      border: '1px solid #d1d5db',
      borderRadius: '20px',
      fontSize: '14px',
      resize: 'none',
      minHeight: '44px',
      maxHeight: '120px',
      fontFamily: 'inherit',
      backgroundColor: isListening ? '#f0fdf4' : 'white'
    }}
    disabled={backendStatus !== 'connected' || isListening}
    rows="1"
    />

    {/* TTS Button */}
    <button
    onClick={isSpeaking ? stopSpeaking : () => speakText('Merhaba, ben EyayOS AI asistanınız!')}
    style={{
      width: '44px',
      height: '44px',
      borderRadius: '50%',
      border: 'none',
      backgroundColor: isSpeaking ? '#ef4444' : '#8b5cf6',
      color: 'white',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      cursor: 'pointer',
      transition: 'all 0.2s'
    }}
    title={isSpeaking ? 'Konuşmayı durdur' : 'Test konuşma'}
    >
    {isSpeaking ? <VolumeX size={20} /> : <Volume2 size={20} />}
    </button>

    {/* Send Button */}
    <button
    onClick={() => sendMessage()}
    disabled={!inputMessage.trim() || isLoading || backendStatus !== 'connected'}
    style={{
      width: '44px',
      height: '44px',
      borderRadius: '50%',
      border: 'none',
      backgroundColor: !inputMessage.trim() || isLoading || backendStatus !== 'connected' ? '#d1d5db' : '#3b82f6',
          color: 'white',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          cursor: !inputMessage.trim() || isLoading || backendStatus !== 'connected' ? 'not-allowed' : 'pointer',
          transition: 'background-color 0.2s'
    }}
    >
    <Send size={20} />
    </button>
    </div>

    {/* Status */}
    {(isListening || isSpeaking) && (
      <div style={{
        marginTop: '8px',
        fontSize: '12px',
        color: '#6b7280',
        display: 'flex',
        alignItems: 'center',
        gap: '16px'
      }}>
      {isListening && <span>🎤 Ses tanıma aktif - konuşun...</span>}
      {isSpeaking && <span>🔊 Sesli yanıt oynatılıyor...</span>}
      </div>
    )}
    </div>
    </div>
  );
};

export default Chat;
