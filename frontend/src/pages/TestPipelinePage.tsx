import { useState } from "react";
import { 
  Activity, 
  FileText, 
  Edit3, 
  Settings, 
  Eye, 
  PlusCircle, 
  History,
  LayoutDashboard,
  ChevronRight
} from "lucide-react";

import HealthCheckPanel from "../components/TestPipeline/HealthCheckPanel";
import AgentFormCreator from "../components/TestPipeline/AgentFormCreator";
import TicketCreator from "../components/TestPipeline/TicketCreator";
import TicketProgressPanel from "../components/TestPipeline/TicketProgressPanel";
import FormWorkflowManager from "../components/TestPipeline/FormWorkflowManager";
import WorkflowPreviewPage from "../components/TestPipeline/WorkflowPreviewPage";
import FormEditorPage from "../components/TestPipeline/FormEditorPage";

export default function TestPipelinePage() {
  const [activeTab, setActiveTab] = useState("health");
  const [formId, setFormId] = useState(null);
  const [ticketId, setTicketId] = useState(null);

  const menuItems = [
    { 
      id: "health", 
      label: "Status do Sistema", 
      icon: Activity,
      component: <HealthCheckPanel />,
      description: "Monitoramento e saúde dos serviços"
    },
    { 
      id: "agent", 
      label: "Criar Formulário", 
      icon: FileText,
      component: <AgentFormCreator onCreated={setFormId} />,
      description: "Gerar formulários via IA"
    },
    { 
      id: "updtform", 
      label: "Editar Formulários", 
      icon: Edit3,
      component: <FormEditorPage onCreated={setFormId} />,
      description: "Modificar formulários existentes"
    },
    { 
      id: "managerform", 
      label: "Configurar Workflows", 
      icon: Settings,
      component: <FormWorkflowManager onCreated={setFormId} />,
      description: "Gerenciar fluxos de trabalho"
    },
    { 
      id: "previewpage", 
      label: "Visualizar Workflow", 
      icon: Eye,
      component: <WorkflowPreviewPage onCreated={setFormId} />,
      description: "Preview dos fluxos configurados"
    },
    { 
      id: "ticket", 
      label: "Novo Atendimento", 
      icon: PlusCircle,
      component: <TicketCreator formId={formId} onCreated={setTicketId} />,
      description: "Criar ticket de atendimento"
    },
    { 
      id: "progress", 
      label: "Histórico", 
      icon: History,
      component: <TicketProgressPanel ticketId={ticketId} />,
      description: "Acompanhar progresso dos tickets"
    },
  ];

  const activeItem = menuItems.find((item) => item.id === activeTab);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 shadow-sm">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-br from-blue-600 to-blue-700 rounded-lg flex items-center justify-center shadow-md">
                <LayoutDashboard className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-slate-800">Pipeline de Atendimento</h1>
                <p className="text-sm text-slate-500">Sistema de gerenciamento inteligente</p>
              </div>
            </div>
            <div className="flex items-center space-x-2 text-sm text-slate-600">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
              <span>Sistema operacional</span>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-6 py-8">
        <div className="grid grid-cols-12 gap-6">
          {/* Sidebar Navigation */}
          <aside className="col-span-3">
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
              <div className="p-4 bg-gradient-to-r from-slate-50 to-slate-100 border-b border-slate-200">
                <h2 className="text-sm font-semibold text-slate-700 uppercase tracking-wide">
                  Navegação
                </h2>
              </div>
              <nav className="p-2">
                {menuItems.map((item) => {
                  const Icon = item.icon;
                  const isActive = activeTab === item.id;
                  
                  return (
                    <button
                      key={item.id}
                      onClick={() => setActiveTab(item.id)}
                      className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg mb-1 transition-all duration-200 ${
                        isActive
                          ? "bg-blue-50 text-blue-700 shadow-sm"
                          : "text-slate-600 hover:bg-slate-50 hover:text-slate-900"
                      }`}
                    >
                      <Icon className={`w-5 h-5 ${isActive ? "text-blue-600" : ""}`} />
                      <span className={`text-sm font-medium flex-1 text-left ${isActive ? "font-semibold" : ""}`}>
                        {item.label}
                      </span>
                      {isActive && <ChevronRight className="w-4 h-4 text-blue-600" />}
                    </button>
                  );
                })}
              </nav>
            </div>

            {/* Info Cards */}
            <div className="mt-6 space-y-3">
              {formId && (
                <div className="bg-green-50 border border-green-200 rounded-lg p-3">
                  <p className="text-xs font-semibold text-green-700 mb-1">Formulário Ativo</p>
                  <p className="text-xs text-green-600 font-mono truncate">{formId}</p>
                </div>
              )}
              {ticketId && (
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
                  <p className="text-xs font-semibold text-blue-700 mb-1">Ticket Selecionado</p>
                  <p className="text-xs text-blue-600 font-mono truncate">{ticketId}</p>
                </div>
              )}
            </div>
          </aside>

          {/* Main Content */}
          <main className="col-span-9">
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
              {/* Content Header */}
              <div className="p-6 bg-gradient-to-r from-slate-50 to-white border-b border-slate-200">
                <div className="flex items-start justify-between">
                  <div>
                    <h2 className="text-xl font-bold text-slate-800 mb-1">
                      {activeItem?.label}
                    </h2>
                    <p className="text-sm text-slate-600">
                      {activeItem?.description}
                    </p>
                  </div>
                  {activeItem?.icon && (
                    <div className="w-12 h-12 bg-gradient-to-br from-blue-100 to-blue-200 rounded-lg flex items-center justify-center">
                      <activeItem.icon className="w-6 h-6 text-blue-700" />
                    </div>
                  )}
                </div>
              </div>

              {/* Content Body */}
              <div className="p-6">
                {activeItem?.component}
              </div>
            </div>
          </main>
        </div>
      </div>
    </div>
  );
}