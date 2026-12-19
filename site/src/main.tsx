import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { ThemeProvider } from 'merci-ui';
import 'merci-ui/styles.css';
import './styles/site.css';
import { App } from './App';

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <ThemeProvider defaultTheme="system" storageKey="merci-theme">
      <App />
    </ThemeProvider>
  </StrictMode>
);
