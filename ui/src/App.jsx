import React, { useEffect, useState } from 'react';
import axios from 'axios';

const PROVIDER_URL = 'http://localhost:8000';
const CLIENT_BACKEND_URL = 'http://localhost:8001';
const REDIRECT_URI = 'http://localhost:5173/callback';
const CLIENT_ID = 'client-id';

function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    checkAuth();
  }, []);

  const checkAuth = async () => {
    try {
      const response = await axios.get(`${CLIENT_BACKEND_URL}/me/`, { withCredentials: true });
      setUser(response.data);
    } catch (err) {
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  const login = async () => {
    try {
      const response = await axios.get(`${CLIENT_BACKEND_URL}/auth/login-url/`, { withCredentials: true });
      window.location.href = response.data.url;
    } catch (err) {
      console.error("Failed to get login URL", err);
    }
  };

  const logout = async () => {
    await axios.post(`${CLIENT_BACKEND_URL}/logout/`, {}, { withCredentials: true });
    setUser(null);
  };

  // Handle callback
  useEffect(() => {
    const urlParams = new URLSearchParams(window.location.search);
    const code = urlParams.get('code');
    if (code && window.location.pathname === '/callback') {
      exchangeCode(code);
    }
  }, []);

  const exchangeCode = async (code) => {
    try {
      setLoading(true);
      await axios.post(`${CLIENT_BACKEND_URL}/auth/callback/`, { code }, { withCredentials: true });
      window.history.replaceState({}, document.title, "/");
      await checkAuth();
    } catch (err) {
      console.error("Failed to exchange code", err);
      setLoading(false);
    }
  };

  if (loading) return <div>Loading...</div>;

  return (
    <div style={{ padding: '20px' }}>
      <h1>OAuth OIDC Demo</h1>
      {!user ? (
        <button onClick={login}>Login with Provider</button>
      ) : (
        <div>
          <p>Welcome, {user.username} ({user.email})</p>
          <button onClick={logout}>Logout</button>
          <hr />
          <Dashboard />
        </div>
      )}
    </div>
  );
}

function Dashboard() {
  const [data, setData] = useState(null);

  const fetchData = async () => {
    try {
      // This call should trigger silent refresh if needed
      const response = await axios.get(`${CLIENT_BACKEND_URL}/me/`, { withCredentials: true });
      setData(response.data);
    } catch (err) {
      if (err.response?.status === 401) {
        alert("Session expired. Please login again.");
        window.location.reload();
      }
    }
  };

  return (
    <div>
      <h3>Dashboard</h3>
      <button onClick={fetchData}>Fetch Protected Data</button>
      {data && <pre>{JSON.stringify(data, null, 2)}</pre>}
    </div>
  );
}

export default App;
