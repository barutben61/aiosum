        <div style={{ display: 'flex', gap: '12px', alignItems: 'flex-end' }}>
          <textarea
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Mesajınızı yazın veya mikrofonu kullanın... (Enter: gönder)"
            style={{
              flex: 1,
              padding: '12px 16px',
              border: '1px solid #d1d5db',
              borderRadius: '20px',
              fontSize: '14px',
              resize: 'none',
              minHeight: '44px',
              maxHeight: '120px',
              fontFamily: 'inherit'
            }}
            disabled={backendStatus !== 'connected'}
            rows="1"
          />
          
          {/* Speech Controls */}
          <SpeechControls
            onSpeechResult={handleSpeechResult}
            onSpeechStart={handleSpeechStart}
            onSpeechEnd={handleSpeechEnd}
          />
          
          <button
            onClick={sendMessage}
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
