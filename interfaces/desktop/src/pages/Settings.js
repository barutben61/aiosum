import React, { useState } from 'react';
import { Settings as SettingsIcon, Save, RefreshCw } from 'lucide-react';

const Settings = ({ backendStatus, checkBackendStatus }) => {
  const [settings, setSettings] = useState({
    apiEndpoint: 'http://localhost:8000',
    theme: 'light',
    autoRefresh: true,
    notifications: true
  });

  const handleSettingChange = (key, value) => {
    setSettings(prev => ({ ...prev, [key]: value }));
  };

  const saveSettings = () => {
    // Save to localStorage for now
    localStorage.setItem('eyayos-settings', JSON.stringify(settings));
    alert('Ayarlar kaydedildi!');
  };

  return (
    <div className="page">
      <div className="page-header">
        <h1 className="page-title">Settings</h1>
        <p className="page-subtitle">EyayOS desktop arayüzünü özelleştirin</p>
      </div>

      {/* API Settings */}
      <div className="card">
        <h2 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px', display: 'flex', alignItems: 'center' }}>
          <SettingsIcon size={18} style={{ marginRight: '8px' }} />
          API Ayarları
        </h2>
        
        <div style={{ marginBottom: '16px' }}>
                    <label style={{ display: 'block', fontSize: '14px', fontWeight: '500', marginBottom: '8px' }}>
            API Endpoint
          </label>
          <div style={{ display: 'flex', gap: '8px' }}>
            <input
              type="text"
              value={settings.apiEndpoint}
              onChange={(e) => handleSettingChange('apiEndpoint', e.target.value)}
              className="input"
              style={{ flex: 1 }}
            />
            <button
              onClick={checkBackendStatus}
              className="btn btn-secondary"
              title="Bağlantıyı test et"
            >
              <RefreshCw size={16} />
            </button>
          </div>
          <div style={{ marginTop: '8px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <div style={{
              width: '8px',
              height: '8px',
              borderRadius: '50%',
              backgroundColor: backendStatus === 'connected' ? '#10b981' : 
                             backendStatus === 'checking' ? '#f59e0b' : '#ef4444'
            }} />
            <span style={{ fontSize: '14px', color: '#6b7280' }}>
              {backendStatus === 'connected' ? 'Bağlı' : 
               backendStatus === 'checking' ? 'Kontrol ediliyor...' : 'Bağlantı yok'}
            </span>
          </div>
        </div>
      </div>

      {/* Appearance Settings */}
      <div className="card">
        <h2 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px' }}>
          Görünüm
        </h2>
        
        <div style={{ marginBottom: '16px' }}>
          <label style={{ display: 'block', fontSize: '14px', fontWeight: '500', marginBottom: '8px' }}>
            Tema
          </label>
          <select
            value={settings.theme}
            onChange={(e) => handleSettingChange('theme', e.target.value)}
            className="input"
          >
            <option value="light">Açık</option>
            <option value="dark">Koyu</option>
            <option value="system">Sistem</option>
          </select>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
          <div>
            <h3 style={{ fontSize: '14px', fontWeight: '500', margin: 0 }}>Otomatik Yenileme</h3>
            <p style={{ fontSize: '12px', color: '#6b7280', margin: 0 }}>Servis durumunu otomatik yenile</p>
          </div>
          <input
            type="checkbox"
            checked={settings.autoRefresh}
            onChange={(e) => handleSettingChange('autoRefresh', e.target.checked)}
            style={{ width: '16px', height: '16px' }}
          />
        </div>

        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div>
            <h3 style={{ fontSize: '14px', fontWeight: '500', margin: 0 }}>Bildirimler</h3>
            <p style={{ fontSize: '12px', color: '#6b7280', margin: 0 }}>Sistem bildirimlerini göster</p>
          </div>
          <input
            type="checkbox"
            checked={settings.notifications}
            onChange={(e) => handleSettingChange('notifications', e.target.checked)}
            style={{ width: '16px', height: '16px' }}
          />
        </div>
      </div>

      {/* About */}
      <div className="card">
        <h2 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '16px' }}>
          Hakkında
        </h2>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
            <span style={{ color: '#6b7280' }}>Uygulama:</span>
            <span style={{ fontWeight: '500' }}>EyayOS Desktop Interface</span>
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
            <span style={{ color: '#6b7280' }}>Sürüm:</span>
            <span style={{ fontWeight: '500' }}>1.0.0</span>
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
            <span style={{ color: '#6b7280' }}>Platform:</span>
            <span style={{ fontWeight: '500' }}>Electron + React</span>
          </div>
        </div>
      </div>

      {/* Save Button */}
      <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
        <button onClick={saveSettings} className="btn btn-primary">
          <Save size={16} />
          Ayarları Kaydet
        </button>
      </div>
    </div>
  );
};

export default Settings;
