import React, { useCallback, useEffect, useMemo, useState } from "react";
import ReactFlow, {
  ReactFlowProvider,
  Background,
  Controls,
  MiniMap,
  Node,
  Edge,
  MarkerType,
  useNodesState,
  useEdgesState,
  Position,
  FitViewOptions,
} from "reactflow";
import "reactflow/dist/style.css";

interface WorkflowStep {
  id: string;
  name: string;
  step_number: number;
  type?: "task" | "gateway";
  action_type?: "manual" | "automatic";
  required_role?: string;
  conditions?: {
    field: string;
    operator: string;
    value: any;
    next_step_id: string;
  }[];
}

interface TicketFlowProps {
  progressions?: { action: string }[];
  onNodeClick?: (stepId: string) => void;
  fitViewOptions?: FitViewOptions;
}

const mockWorkflowSteps: WorkflowStep[] = [
  { id: "step-1", name: "Aberto", step_number: 1, type: "task", action_type: "automatic", required_role: "RH" },
  { id: "step-2", name: "Avaliação RH", step_number: 2, type: "task", action_type: "manual", required_role: "RH" },
  {
    id: "step-3",
    name: "Gateway: Saldo Suficiente?",
    step_number: 3,
    type: "gateway",
    conditions: [
      { field: "form_data.saldo", operator: ">=", value: 30, next_step_id: "step-4" },
      { field: "form_data.saldo", operator: "<", value: 30, next_step_id: "step-7" },
    ],
  },
  { id: "step-4", name: "Aprovação Gestor", step_number: 4, type: "task", action_type: "manual", required_role: "Gestor área" },
  {
    id: "step-5",
    name: "Gateway: Aprovação RH/Compliance?",
    step_number: 5,
    type: "gateway",
    conditions: [
      { field: "form_data.requires_compliance", operator: "==", value: true, next_step_id: "step-6" },
      { field: "form_data.requires_compliance", operator: "==", value: false, next_step_id: "step-8" },
    ],
  },
  { id: "step-6", name: "Confirmação RH", step_number: 6, type: "task", action_type: "manual", required_role: "RH" },
  { id: "step-7", name: "Férias Negada", step_number: 7, type: "task", action_type: "manual", required_role: "RH" },
  { id: "step-8", name: "Férias Aprovada", step_number: 8, type: "task", action_type: "manual", required_role: "RH" },
];

function GatewayNodeLabel({ label }: { label: string }) {
  return (
    <div
      style={{
        display: "inline-flex",
        alignItems: "center",
        justifyContent: "center",
        width: 110,
        height: 110,
        transform: "rotate(-45deg)",
      }}
    >
      <span
        style={{
          background: "transparent",
          padding: 8,
          borderRadius: 8,
          transform: "rotate(45deg)",
          fontWeight: 600,
        }}
      >
        {label}
      </span>
    </div>
  );
}

export default function TicketFlow({
  progressions = [],
  onNodeClick,
  fitViewOptions = { padding: 0.5 },
}: TicketFlowProps) {
  const [selectedStepId, setSelectedStepId] = useState<string | null>(null);

  const completedSet = useMemo(() => {
    return new Set(progressions.map((p) => p.action));
  }, [progressions]);

  const currentStepName = useMemo(() => {
    if (!progressions || progressions.length === 0) return "";
    return progressions[progressions.length - 1].action ?? "";
  }, [progressions]);

  const [nodes, setNodes, onNodesChange] = useNodesState<Node[]>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<Edge[]>([]);

  useEffect(() => {
    const updatedNodes: Node[] = mockWorkflowSteps.map((step, idx) => {
      const baseX = idx * 210;
      const baseY = step.type === "gateway" ? 120 * (idx % 2) : 0;

      const isCurrent = step.name === currentStepName;
      const isCompleted = completedSet.has(step.name);
      const isSelected = step.id === selectedStepId;

      const borderColor = isSelected
        ? "#f59e0b"
        : isCurrent
        ? "#2563eb"
        : isCompleted
        ? "#10b981"
        : "#cbd5e1";

      const background =
        step.type === "gateway"
          ? "#fefce8"
          : isSelected
          ? "#fff7ed"
          : isCurrent
          ? "#e0f2fe"
          : isCompleted
          ? "#dcfce7"
          : "#f8fafc";

      return {
        id: step.id,
        position: { x: baseX, y: baseY },
        data: {
          label: step.type === "gateway" ? <GatewayNodeLabel label={step.name} /> : step.name,
        },
        style: {
          minWidth: 160,
          padding: 12,
          borderRadius: 8,
          border: "2px solid",
          borderColor,
          background,
          boxShadow: isCurrent ? "0 4px 14px rgba(37,99,235,0.12)" : undefined,
        },
        sourcePosition: Position.Right,
        targetPosition: Position.Left,
        type: "default",
      };
    });

    setNodes(updatedNodes);
  }, [selectedStepId, currentStepName, completedSet]);

  useEffect(() => {
    const edges: Edge[] = [];

    mockWorkflowSteps.forEach((step) => {
      if (step.type === "gateway" && step.conditions) {
        step.conditions.forEach((cond, i) => {
          edges.push({
            id: `e-${step.id}-${cond.next_step_id}-${i}`,
            source: step.id,
            target: cond.next_step_id,
            label: `${cond.field} ${cond.operator} ${cond.value}`,
            animated: true,
            style: { stroke: "#f59e0b" },
            markerEnd: { type: MarkerType.ArrowClosed },
          });
        });
      } else {
        const nextStep = mockWorkflowSteps.find((s) => s.step_number === step.step_number + 1);
        if (nextStep) {
          const isCompleted = completedSet.has(step.name);
          edges.push({
            id: `e-${step.id}-${nextStep.id}`,
            source: step.id,
            target: nextStep.id,
            animated: isCompleted,
            style: { stroke: isCompleted ? "#10b981" : "#94a3b8" },
            markerEnd: { type: MarkerType.ArrowClosed },
          });
        }
      }
    });

    setEdges(edges);
  }, [completedSet]);

  const onNodeClickLocal = useCallback(
    (_: React.MouseEvent, node: Node) => {
      setSelectedStepId(node.id);
      if (onNodeClick) onNodeClick(node.id);
    },
    [onNodeClick]
  );

  return (
    <div className="w-full h-96 border rounded p-2 bg-white" style={{ minHeight: 420 }}>
      <ReactFlowProvider>
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          nodesDraggable={false}
          nodesConnectable={false}
          fitView
          onNodeClick={onNodeClickLocal}
          attributionPosition="bottom-left"
          fitViewOptions={fitViewOptions}
        >
          <Background gap={16} color="#f1f5f9" />
          <Controls />
          <MiniMap
            nodeStrokeColor={(n) => (n.style as any)?.borderColor ?? "#888"}
            nodeColor={(n) => (n.style as any)?.background ?? "#fff"}
            nodeBorderRadius={8}
          />
        </ReactFlow>
      </ReactFlowProvider>
    </div>
  );
}