import React from 'react';
import { 
  LayoutDashboard, 
  MessageCircle, 
  FileText, 
  Settings,
  Brain
} from 'lucide-react';

const Sidebar = ({ currentPage, onPageChange, backendStatus }) => {
  const menuItems = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'chat', label: 'AI Chat', icon: MessageCircle },
    { id: 'analysis', label: 'Text Analysis', icon: FileText },
    { id: 'settings', label: 'Settings', icon: Settings }
  ];

  const getStatusInfo = () => {
    switch (backendStatus) {
      case 'connected':
        return { text: 'Backend Connected', class: 'status-connected' };
      case 'disconnected':
        return { text: 'Backend Disconnected', class: 'status-disconnected' };
      case 'checking':
        return { text: 'Checking...', class: 'status-checking' };
      default:
        return { text: 'Unknown', class: 'status-disconnected' };
    }
  };

  const statusInfo = getStatusInfo();

  return (
    <div className="sidebar">
      {/* Header */}
      <div className="sidebar-header">
        <div style={{ display: 'flex', alignItems: 'center', marginBottom: '10px' }}>
          <Brain size={32} style={{ marginRight: '12px' }} />
          <div>
            <h1>EyayOS</h1>
            <p>AI Desktop Interface</p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="sidebar-nav">
        {menuItems.map(item => {
          const Icon = item.icon;
          return (
            <button
              key={item.id}
              className={`nav-item ${currentPage === item.id ? 'active' : ''}`}
              onClick={() => onPageChange(item.id)}
            >
              <Icon />
              {item.label}
            </button>
          );
        })}
      </nav>

      {/* Footer */}
      <div className="sidebar-footer">
        <div className="status-indicator">
          <div className={`status-dot ${statusInfo.class}`}></div>
          {statusInfo.text}
        </div>
      </div>
    </div>
  );
};

export default Sidebar;
