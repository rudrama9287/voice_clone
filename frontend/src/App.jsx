import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import Layout from './components/Layout'
import { Login, Register } from './pages/Auth'
import TextToVoice from './pages/TextToVoice'
import VoiceToVoice from './pages/VoiceToVoice'
import VoiceLibrary from './pages/VoiceLibrary'
import History from './pages/History'

function Guard({ children }) {
  const { user } = useAuth()
  return user ? children : <Navigate to="/login" replace />
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login"    element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/" element={<Guard><Layout /></Guard>}>
            <Route index             element={<TextToVoice />} />
            <Route path="convert"    element={<VoiceToVoice />} />
            <Route path="library"    element={<VoiceLibrary />} />
            <Route path="history"    element={<History />} />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
