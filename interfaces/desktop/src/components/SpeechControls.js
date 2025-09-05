import React, { useState, useRef } from 'react';
import { Mic, MicOff, Volume2, VolumeX } from 'lucide-react';

const SpeechControls = ({ onSpeechResult, onSpeechStart, onSpeechEnd }) => {
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const recognitionRef = useRef(null);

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
      onSpeechStart && onSpeechStart();
    };

    recognitionRef.current.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      onSpeechResult && onSpeechResult(transcript);
    };

    recognitionRef.current.onend = () => {
      setIsListening(false);
      onSpeechEnd && onSpeechEnd();
    };

    recognitionRef.current.onerror = (event) => {
      console.error('Speech recognition error:', event.error);
      setIsListening(false);
      onSpeechEnd && onSpeechEnd();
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

    // Stop any ongoing speech
    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = 'tr-TR';
    utterance.rate = 0.9;
    utterance.pitch = 1;

    utterance.onstart = () => {
      setIsSpeaking(true);
    };

    utterance.onend = () => {
      setIsSpeaking(false);
    };

    utterance.onerror = () => {
      setIsSpeaking(false);
    };

    window.speechSynthesis.speak(utterance);
  };

    const stopSpeaking = () => {
    window.speechSynthesis.cancel();
    setIsSpeaking(false);
  };

  return (
    <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
      {/* Speech to Text (STT) */}
      <button
        onClick={isListening ? stopListening : startListening}
        style={{
          width: '36px',
          height: '36px',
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
        title={isListening ? 'Dinlemeyi durdur' : 'Ses tanıma başlat'}
      >
        {isListening ? <MicOff size={16} /> : <Mic size={16} />}
      </button>

      {/* Text to Speech (TTS) */}
      <button
        onClick={isSpeaking ? stopSpeaking : () => speakText('Merhaba, ben EyayOS!')}
        style={{
          width: '36px',
          height: '36px',
          borderRadius: '50%',
          border: 'none',
          backgroundColor: isSpeaking ? '#ef4444' : '#3b82f6',
          color: 'white',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          cursor: 'pointer',
          transition: 'all 0.2s'
        }}
        title={isSpeaking ? 'Konuşmayı durdur' : 'Test konuşma'}
      >
        {isSpeaking ? <VolumeX size={16} /> : <Volume2 size={16} />}
      </button>

      {/* Status indicator */}
      {(isListening || isSpeaking) && (
        <span style={{ fontSize: '12px', color: '#6b7280' }}>
          {isListening ? '🎤 Dinliyor...' : '🔊 Konuşuyor...'}
        </span>
      )}
    </div>
  );
};

export default SpeechControls;
