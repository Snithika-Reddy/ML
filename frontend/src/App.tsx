import React from 'react';
import { ToastProvider } from './components/Toast';
import { ThreeStepApp } from './pages/ThreeStepApp';

export function App() {
  return (
    <ToastProvider>
      <ThreeStepApp />
    </ToastProvider>
  );
}

export default App;

