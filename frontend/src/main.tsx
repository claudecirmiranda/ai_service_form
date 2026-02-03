// main.tsx
import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import App from "./App";
import "./index.css"; // estilos globais, se houver

// Componente de Navegação global
const Navbar: React.FC = () => (
  <nav style={{ padding: "1rem", backgroundColor: "#f5f5f5" }}>
    <a href="/" style={{ textDecoration: "none", fontWeight: "bold", color: "#333" }}>
      🏠 Form Builder
    </a>
  </nav>
);

// Componente que envolve a App com Navbar
const RootApp: React.FC = () => (
  <>
    <Navbar />
    <App />
  </>
);

const root = ReactDOM.createRoot(document.getElementById("root")!);
root.render(
  <React.StrictMode>
    <BrowserRouter>
      <RootApp />
    </BrowserRouter>
  </React.StrictMode>
);
