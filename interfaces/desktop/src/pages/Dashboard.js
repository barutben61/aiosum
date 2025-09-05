import React, { useState, useEffect } from 'react';
import { Activity, MessageCircle, FileText, Users, Clock } from 'lucide-react';

const Dashboard = ({ backendStatus }) => {
  const [services, setServices] = useState([]);
  const [stats, setStats] = useState({
    totalChats: 0,
    totalAnalyses: 0,
    uptime: '0h 0m',
    activeUsers: 1
  });

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      const response = await fetch('http://localhost:8000/services/status');
      if (response.ok) {
        const data = await response.json();
        const servicesList = Object.entries(data.services || {}).map(([name, info]) => ({
          name,
          status: info.status || 'unknown',
          url: info.url || ''
        }));
        setServices(servicesList);
      }
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
    }
  };

  return (
    <div className="page">
      <div className="page-header">
        <h1 className="page-title">Dashboard</h1>
        <p className="page-subtitle">EyayOS sistem durumu ve genel bakış</p>
      </div>

      {/* Stats Cards */}
      <div className="card-grid">
        <div className="card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div>
              <h3 style={{ color: '#6b7280', fontSize: '14px', marginBottom: '8px' }}>Total Chats</h3>
              <p style={{ fontSize: '24px', fontWeight: 'bold', color: '#1f2937' }}>{stats.totalChats}</p>
            </div>
            <MessageCircle size={32} color="#3b82f6" />
          </div>
        </div>

        <div className="card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div>
              <h3 style={{ color: '#6b7280', fontSize: '14px', marginBottom: '8px' }}>Text Analyses</h3>
              <p style={{ fontSize: '24px', fontWeight: 'bold', color: '#1f2937' }}>{stats.totalAnalyses}</p>
            </div>
            <FileText size={32} color="#10b981" />
          </div>
        </div>

        <div className="card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div>
              <h3 style={{ color: '#6b7280', fontSize: '14px', marginBottom: '8px' }}>Uptime</h3>
              <p style={{ fontSize: '24px', fontWeight: 'bold', color: '#1f2937' }}>{stats.uptime}</p>
            </div>
            <Clock size={32} color="#8b5cf6" />
          </div>
        </div>

        <div className="card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div>
              <h3 style={{ color: '#6b7280', fontSize: '14px', marginBottom: '8px' }}>Active Users</h3>
              <p style={{ fontSize: '24px', fontWeight: 'bold', color: '#1f2937' }}>{stats.activeUsers}</p>
            </div>
            <Users size={32} color="#f59e0b" />
          </div>
        </div>
      </div>

      {/* Services Status */}
      <div className="card">
        <h2 style={{ fontSize: '20px', fontWeight: 'bold', marginBottom: '20px' }}>Services Status</h2>
        
        {services.length > 0 ? (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '16px' }}>
            {services.map(service => (
              <div key={service.name} style={{ 
                padding: '16px', 
                border: '1px solid #e5e7eb', 
                borderRadius: '8px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between'
              }}>
                <div>
                  <h3 style={{ fontWeight: '600', textTransform: 'capitalize', marginBottom: '4px' }}>
                    {service.name} Service
                  </h3>
                  <p style={{ fontSize: '12px', color: '#6b7280' }}>{service.url}</p>
                </div>
                <div style={{
                  padding: '4px 8px',
                  borderRadius: '12px',
                  fontSize: '12px',
                  fontWeight: '500',
                  backgroundColor: service.status === 'healthy' ? '#dcfce7' : '#fee2e2',
                  color: service.status === 'healthy' ? '#166534' : '#dc2626'
                }}>
                  {service.status === 'healthy' ? 'Healthy' : 'Down'}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p style={{ color: '#6b7280', textAlign: 'center', padding: '40px' }}>
            {backendStatus === 'connected' ? 'Loading services...' : 'Backend connection required'}
          </p>
        )}
      </div>

      {/* Quick Actions */}
      <div className="card">
        <h2 style={{ fontSize: '20px', fontWeight: 'bold', marginBottom: '20px' }}>Quick Actions</h2>
        
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px' }}>
          <button className="btn btn-primary" style={{ padding: '16px', justifyContent: 'flex-start' }}>
            <MessageCircle size={20} />
            Start New Chat
          </button>
          
          <button className="btn btn-secondary" style={{ padding: '16px', justifyContent: 'flex-start' }}>
            <FileText size={20} />
            Analyze Text
          </button>
          
          <button className="btn btn-secondary" style={{ padding: '16px', justifyContent: 'flex-start' }}>
            <Activity size={20} />
            System Status
          </button>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
