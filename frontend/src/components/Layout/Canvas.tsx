// components/Layout/Canvas.tsx
import React from "react";
import ProcessElement from "../BPMN/ProcessElement";

const Canvas: React.FC = () => {
  return (
    <div className="flex-1 relative bg-white">
      <div className="h-12 border-b bg-gray-50 flex gap-2 items-center px-4">
        <button className="px-2 py-1 border rounded hover:bg-blue-100">↶ Desfazer</button>
        <button className="px-2 py-1 border rounded hover:bg-blue-100">↷ Refazer</button>
      </div>

      <div className="absolute inset-0 bg-[radial-gradient(circle,#e0e0e0_1px,transparent_1px)] bg-[length:20px_20px]">
        <ProcessElement type="start" x={50} y={150} label="Início" />
        <ProcessElement type="task" x={200} y={150} label="Preencher Formulário" />
        <ProcessElement type="gateway" x={380} y={150} label="Valor > R$ 5k?" />
        <ProcessElement type="end" x={680} y={150} label="Fim" />

      </div>
    </div>
  );
};

export default Canvas;
