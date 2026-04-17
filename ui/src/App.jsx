import React, { useEffect, useState } from 'react';
import axios from 'axios';

const CLIENT_BACKEND_URL = 'http://localhost:8001';

function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    checkAuth();
  }, []);

  const checkAuth = async () => {
    try {
      const response = await axios.get(`${CLIENT_BACKEND_URL}/me/`, { withCredentials: true });
      setUser(response.data);
      setError(null);
    } catch (err) {
      setUser(null);
      // If we are not authenticated and not already in a login flow, try to auto-login
      const urlParams = new URLSearchParams(window.location.search);
      const isCallback = window.location.pathname === '/callback';
      const loginFailed = urlParams.get('login_failed');

      if (!isCallback && !loginFailed) {
        console.log("Not authenticated, initiating auto-login...");
        login();
        return; // login() redirects, so we stop here
      }
      
      if (loginFailed) {
        setError("Automatic login failed. Please try again manually.");
      }
    } finally {
      setLoading(false);
    }
  };

  const login = () => {
    window.location.href = `${CLIENT_BACKEND_URL}/auth/login/custom-oidc/`;
  };

  const logout = async () => {
    await axios.post(`${CLIENT_BACKEND_URL}/logout/`, {}, { withCredentials: true });
    setUser(null);
  };

  if (loading) return <div>Loading and checking authentication...</div>;

  return (
    <div style={{ padding: '20px' }}>
      <h1>OAuth OIDC Demo</h1>
      {error && <div style={{ color: 'red', marginBottom: '10px' }}>{error}</div>}
      
      {!user ? (
        <button onClick={login}>Login with Provider</button>
      ) : (
        <div>
          <p>Welcome, {user.username} ({user.email})</p>
          <button onClick={logout}>Logout</button>
          <hr />
          <Dashboard onAuthError={() => checkAuth()} />
        </div>
      )}
    </div>
  );
}

function Dashboard({ onAuthError }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);

  const fetchData = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${CLIENT_BACKEND_URL}/me/`, { withCredentials: true });
      setData(response.data);
    } catch (err) {
      if (err.response?.status === 401) {
        console.warn("Session expired during request.");
        onAuthError();
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h3>Dashboard</h3>
      <button onClick={fetchData} disabled={loading}>
        {loading ? 'Fetching...' : 'Fetch Protected Data (Triggers Silent Refresh if needed)'}
      </button>
      {data && (
        <div style={{ marginTop: '10px', padding: '10px', background: '#f0f0f0' }}>
          <h4>Token Status:</h4>
          <pre>{JSON.stringify(data, null, 2)}</pre>
        </div>
      )}
    </div>
  );
}

export default App;
