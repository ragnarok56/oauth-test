import React, { useEffect, useState } from 'react';
import axios from 'axios';

const CLIENT_BACKEND_URL = 'http://localhost:8001';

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

  const login = () => {
    // Standard server-side flow: redirect to backend which redirects to provider
    window.location.href = `${CLIENT_BACKEND_URL}/auth/login/custom-oidc/`;
  };

  const logout = async () => {
    await axios.post(`${CLIENT_BACKEND_URL}/logout/`, {}, { withCredentials: true });
    setUser(null);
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
      <button onClick={fetchData}>Fetch Protected Data (Triggers Silent Refresh if needed)</button>
      {data && <pre>{JSON.stringify(data, null, 2)}</pre>}
    </div>
  );
}

export default App;
