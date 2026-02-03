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
import { getWorkflowWithStepsByForm } from "../../services/api";

export interface WorkflowStep {
    id: string;
    name: string;
    step_number: number;
}

export interface Progression {
    id: string;
    action: string;
    previous_status: string | null;
    new_status: string | null;
    created_at: string;
    performed_by: string | null;
}

interface TicketFlowProps {
    formId: string;
    progressions: Progression[];
    onNodeClick?: (stepId: string) => void;
    fitViewOptions?: FitViewOptions;
}

export default function TicketFlow({
    formId,
    progressions = [],
    onNodeClick,
    fitViewOptions = { padding: 0.5 },
}: TicketFlowProps) {
    const [workflowSteps, setWorkflowSteps] = useState<WorkflowStep[]>([]);
    const [selectedStepId, setSelectedStepId] = useState<string | null>(null);

    const currentStepName = useMemo(() => {
        if (!progressions || progressions.length === 0) return "";
        return progressions[progressions.length - 1].action ?? "";
    }, [progressions]);

    useEffect(() => {
        if (!formId) return;
        const loadWorkflow = async () => {
            try {
                const wf = await getWorkflowWithStepsByForm(formId);
                setWorkflowSteps(wf.steps || []);
            } catch (err) {
                console.error("Erro ao carregar workflow:", err);
            }
        };
        loadWorkflow();
    }, [formId]);

    const completedSet = useMemo(() => {
        return new Set(progressions.map(p => p.action));
    }, [progressions]);

    const steps = useMemo(() => {
        return [...workflowSteps].sort((a, b) => a.step_number - b.step_number);
    }, [workflowSteps]);

    const initialEdges: Edge[] = useMemo(() => {
        return steps.slice(0, -1).map((step, idx) => {
            const nextStep = steps[idx + 1];
            const isCompleted = completedSet.has(step.name);

            return {
                id: `e-${step.id}-${nextStep.id}`,
                source: step.id,
                target: nextStep.id,
                animated: isCompleted,
                style: { stroke: isCompleted ? "#10b981" : "#94a3b8" },
                markerEnd: { type: MarkerType.ArrowClosed },
            };
        });
    }, [steps, completedSet]);

    const [nodes, setNodes, onNodesChange] = useNodesState([]);
    const [edges, setEdges, onEdgesChange] = useEdgesState([]);

    useEffect(() => {
        const updatedEdges: Edge[] = steps.slice(0, -1).map((step, idx) => {
            const nextStep = steps[idx + 1];
            const isCompleted = completedSet.has(step.name);

            return {
                id: `e-${step.id}-${nextStep.id}`,
                source: step.id,
                target: nextStep.id,
                animated: isCompleted,
                style: { stroke: isCompleted ? "#10b981" : "#94a3b8" },
                markerEnd: { type: MarkerType.ArrowClosed },
            };
        });

        setEdges(updatedEdges);
    }, [steps, completedSet]);


    useEffect(() => {
        const updatedNodes: Node[] = steps.map((step, idx) => {
            const x = idx * 220;
            const y = 0;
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

            const background = isSelected
                ? "#fff7ed"
                : isCurrent
                    ? "#e0f2fe"
                    : isCompleted
                        ? "#dcfce7"
                        : "#f8fafc";

            return {
                id: step.id,
                position: { x, y },
                data: { label: step.name },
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
            };
        });

        setNodes(updatedNodes);
    }, [steps, currentStepName, completedSet, selectedStepId]);

    const onNodeClickLocal = useCallback(
        (_: React.MouseEvent, node: Node) => {
            setSelectedStepId(node.id);
            if (onNodeClick) onNodeClick(node.id);
        },
        [onNodeClick]
    );

    return (
        <div className="w-full h-52 border rounded p-2 bg-white">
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
                        nodeStrokeColor={(n) =>
                            (n.style as any)?.borderColor ?? "#888"
                        }
                        nodeColor={(n) =>
                            (n.style as any)?.background ?? "#fff"
                        }
                        nodeBorderRadius={8}
                    />
                </ReactFlow>
            </ReactFlowProvider>
        </div>
    );
}
