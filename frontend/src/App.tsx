import { useEffect, useState } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { useAuthStore } from "./store/authStore";
import ProtectedRoute from "./components/ProtectedRoute";
import DashboardPage from "./pages/DashboardPage";
import NewJobPage from "./pages/NewJobPage";
import JobDetailPage from "./pages/JobDetailPage";
import ReportPage from "./pages/ReportPage";
import ReviewsPage from "./pages/ReviewsPage";

const DEMO_CREDENTIALS = { username: "Ishaan", password: "test1234" };

async function loginAndStoreTokens(): Promise<boolean> {
  const r = await fetch("/api/auth/login/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Accept": "application/json",
    },
    body: JSON.stringify(DEMO_CREDENTIALS),
  });
  if (!r.ok) return false;
  const data = await r.json();
  localStorage.setItem("access_token", data.access);
  localStorage.setItem("refresh_token", data.refresh);
  useAuthStore.getState().setTokens(data.access, data.refresh);
  return true;
}

async function registerDemoUser(): Promise<void> {
  await fetch("/api/auth/register/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Accept": "application/json",
    },
    body: JSON.stringify({
      ...DEMO_CREDENTIALS,
      email: "ishaanreddy28@gmail.com",
      role: "admin",
    }),
  });
}

export default function App() {
  const [ready, setReady] = useState(false);

  useEffect(() => {
    useAuthStore.getState().setUser({
      id: "1",
      username: "Ishaan",
      email: "ishaanreddy28@gmail.com",
      role: "admin",
    });

    (async () => {
      try {
        // Try login first; if it fails (user doesn't exist yet), register then retry
        let ok = await loginAndStoreTokens();
        if (!ok) {
          await registerDemoUser();
          ok = await loginAndStoreTokens();
        }
        if (!ok) {
          console.error("Auto-login failed after registration attempt.");
        }
      } catch (err) {
        console.error("Auto-login failed:", err);
      } finally {
        setReady(true);
      }
    })();
  }, []);

  if (!ready)
    return (
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          height: "100vh",
        }}
      >
        Loading...
      </div>
    );

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <DashboardPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/jobs/new"
          element={
            <ProtectedRoute>
              <NewJobPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/jobs/:id"
          element={
            <ProtectedRoute>
              <JobDetailPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/reports/:jobId"
          element={
            <ProtectedRoute>
              <ReportPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/reviews"
          element={
            <ProtectedRoute>
              <ReviewsPage />
            </ProtectedRoute>
          }
        />
      </Routes>
    </BrowserRouter>
  );
}
