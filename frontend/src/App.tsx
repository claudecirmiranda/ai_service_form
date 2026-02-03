import React from "react";
import { Toaster } from "sonner";
import { Routes, Route } from "react-router-dom";
import FormsListPage from "./pages/FormsListPage";
import FormDetailsPage from "./pages/FormDetailsPage";
import TestPipelinePage from "./pages/TestPipelinePage";

const App: React.FC = () => {
  return (
    <>
      <Routes>
        <Route path="/" element={<FormsListPage />} />
        <Route path="/forms/:id" element={<FormDetailsPage />} />
        <Route path="/test-pipeline" element={<TestPipelinePage />} />
      </Routes>

      {/* Toaster */}
      <Toaster richColors position="top-right" />
    </>
  );
};

export default App;
