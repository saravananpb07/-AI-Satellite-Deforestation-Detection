import { useState } from 'react';
import { BrowserRouter as Router } from 'react-router-dom';
import Layout from './components/layout/Layout';
import Dashboard from './components/pages/Dashboard';
import SatelliteMonitoring from './components/pages/SatelliteMonitoring';
import ForestAreas from './components/pages/ForestAreas';
import DeforestationDetection from './components/pages/DeforestationDetection';
import AlertsPage from './components/pages/Alerts';
import Evidence from './components/pages/Evidence';
import SecurityVerification from './components/pages/SecurityVerification';
import AIModel from './components/pages/AIModel';
import SystemActivity from './components/pages/SystemActivity';
import Settings from './components/pages/Settings';

function App() {
  const [activePage, setActivePage] = useState('dashboard');
  const [selectedEvidenceId, setSelectedEvidenceId] = useState(null);

  const openEvidence = (evidenceId) => {
    setSelectedEvidenceId(evidenceId);
    setActivePage('evidence');
  };

  const renderPage = () => {
    switch (activePage) {
      case 'dashboard': return <Dashboard setActivePage={setActivePage} />;
      case 'satellite': return <SatelliteMonitoring />;
      case 'forest-areas': return <ForestAreas />;
      case 'detection': return <DeforestationDetection />;
      case 'alerts': return <AlertsPage onViewEvidence={openEvidence} />;
      case 'evidence': return <Evidence initialEvidenceId={selectedEvidenceId} />;
      case 'security': return <SecurityVerification />;
      case 'ai-model': return <AIModel />;
      case 'activity': return <SystemActivity />;
      case 'settings': return <Settings />;
      default: return <Dashboard setActivePage={setActivePage} />;
    }
  };

  return (
    <Router>
      <Layout activePage={activePage} setActivePage={setActivePage}>
        {renderPage()}
      </Layout>
    </Router>
  );
}

export default App;
