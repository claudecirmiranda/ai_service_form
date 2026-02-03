// components/Layout/Header.tsx
import React from "react";

const Header: React.FC = () => {
  return (
    <header className="flex justify-between items-center px-6 py-3 bg-gradient-to-r from-slate-800 to-blue-500 text-white shadow-md">
      <div className="text-xl font-bold">🚀 BPM Studio AI</div>
      <div className="flex gap-4 items-center">
        <span>Processo: Aprovação de Compras</span>
        <button className="px-3 py-1 bg-white text-slate-800 rounded shadow hover:bg-blue-100">
          Salvar
        </button>
        <button className="px-3 py-1 bg-white text-slate-800 rounded shadow hover:bg-blue-100">
          Publicar
        </button>
      </div>
    </header>
  );
};

export default Header;
