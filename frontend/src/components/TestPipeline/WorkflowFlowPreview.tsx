// src/components/TestPipeline/WorkflowFlowPreview.tsx
import { useEffect, useMemo } from 'react';
import ReactFlow, {
  Node,
  Edge,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  ConnectionMode,
  NodeTypes,
  Handle,
  Position
} from 'reactflow';
import 'reactflow/dist/style.css';

interface WorkflowStep {
  id?: string;
  step_number?: number;
  name: string;
  required_role: string;
  action_type: "manual" | "automatic";
  step_type: "task" | "gateway" | "start" | "end";
  timeout_hours?: number;
  metadata?: {
    conditions?: Array<{
      field: string;
      operator: string;
      value: any;
      next_step_number: number;
      label: string;
    }>;
    description?: string;
    end_type?: "success" | "rejection" | "terminate";
    next_step_number?: number;
  };
}

interface WorkflowFlowPreviewProps {
  steps: WorkflowStep[];
  currentStepId?: string;
  completedStepIds?: string[];
  highlightCurrent?: boolean;
}

// ---------------- Componentes Node com Status ----------------
const StartNode = ({ data }: { data: any }) => {
  const isCompleted = data.isCompleted;
  const isCurrent = data.isCurrent;

  return (
    <div className={`rounded-full shadow-md w-40 h-40 flex flex-col items-center justify-center text-center gap-1 border-2 relative ${isCompleted ? 'bg-green-200 border-green-400' : 'bg-green-100 border-green-300'
      } ${isCurrent ? 'ring-4 ring-blue-400 ring-offset-2' : ''}`}>
      <Handle type="source" position={Position.Bottom} />
      {isCurrent && (
        <div className="absolute -top-8 left-1/2 transform -translate-x-1/2 bg-blue-600 text-white text-xs font-bold px-3 py-1 rounded-full shadow-lg whitespace-nowrap">
          ATUAL
        </div>
      )}
      {isCompleted && (
        <div className="absolute -top-2 -right-2 bg-green-600 text-white rounded-full w-6 h-6 flex items-center justify-center text-sm">
          ✓
        </div>
      )}
      <div className="text-2xl">🚀</div>
      <div className={`font-bold text-sm ${isCompleted ? 'text-green-900' : 'text-green-800'}`}>
        {data.name}
      </div>
      <div className={`text-xs ${isCompleted ? 'text-green-700' : 'text-green-600'}`}>
        {data.required_role}
      </div>
    </div>
  );
};

const TaskNode = ({ data }: { data: any }) => {
  const isCompleted = data.isCompleted;
  const isCurrent = data.isCurrent;

  return (
    <div className={`rounded-lg px-4 py-3 shadow-md min-w-[140px] relative border-2 ${isCompleted ? 'bg-blue-200 border-blue-400' : 'bg-blue-100 border-blue-300'
      } ${isCurrent ? 'ring-4 ring-blue-400 ring-offset-2' : ''}`}>

      {/* Handles */}
      <Handle type="target" position={Position.Top} />
      <Handle type="target" id="left-target" position={Position.Left} />
      <Handle type="target" id="right-target" position={Position.Right} />
      <Handle type="source" position={Position.Bottom} />
      <Handle type="source" id="left-output" position={Position.Left} />
      <Handle type="source" id="right-output" position={Position.Right} />

      {isCurrent && (
        <div className="absolute -top-8 left-1/2 transform -translate-x-1/2 bg-blue-600 text-white text-xs font-bold px-3 py-1 rounded-full shadow-lg whitespace-nowrap">
          ATUAL
        </div>
      )}
      {isCompleted && (
        <div className="absolute -top-2 -right-2 bg-blue-600 text-white rounded-full w-6 h-6 flex items-center justify-center text-sm">
          ✓
        </div>
      )}

      {/* Conteúdo */}
      <div className="flex items-center justify-center mb-2">
        <span className="text-xl mr-2">📋</span>
        <span className={`text-xs px-2 py-1 rounded-full ${isCompleted ? 'bg-blue-300 text-blue-900' : 'bg-blue-200 text-blue-800'
          }`}>
          {data.action_type}
        </span>
      </div>
      <div className={`font-bold text-sm text-center ${isCompleted ? 'text-blue-900' : 'text-blue-800'
        }`}>
        {data.name}
      </div>
      <div className={`text-xs text-center ${isCompleted ? 'text-blue-700' : 'text-blue-600'
        }`}>
        {data.required_role}
      </div>
      {data.timeout_hours && (
        <div className={`text-xs text-center mt-1 ${isCompleted ? 'text-blue-600' : 'text-blue-500'
          }`}>
          ⏱️ {data.timeout_hours}h
        </div>
      )}
    </div>
  );
};


const GatewayNode = ({ data }: { data: any }) => {
  const isCompleted = data.isCompleted;
  const isCurrent = data.isCurrent;

  return (
    <div className="relative w-40 h-40 flex items-center justify-center">
      <Handle type="target" position={Position.Top} style={{
        transform: 'rotate(45deg) translateY(-50%)',
        background: '#555', borderRadius: '50%'
      }} />
      {isCurrent && (
        <div className="absolute -top-12 left-1/2 transform -translate-x-1/2 bg-blue-600 text-white text-xs font-bold px-3 py-1 rounded-full shadow-lg whitespace-nowrap z-10">
          ATUAL
        </div>
      )}
      {isCompleted && (
        <div className="absolute -top-2 -right-2 bg-yellow-600 text-white rounded-full w-6 h-6 flex items-center justify-center text-sm z-10">
          ✓
        </div>
      )}
      <div className={`rounded-lg shadow-md transform rotate-45 w-full h-full flex items-center justify-center border-2 ${isCompleted ? 'bg-yellow-200 border-yellow-500' : 'bg-yellow-100 border-yellow-400'
        } ${isCurrent ? 'ring-4 ring-blue-400 ring-offset-2' : ''}`}>
        <div className="transform -rotate-45 text-center">
          <div className="text-2xl mb-1">🔀</div>
          <div className={`font-bold text-sm ${isCompleted ? 'text-yellow-900' : 'text-yellow-800'
            }`}>
            {data.name}
          </div>
          <div className={`text-xs ${isCompleted ? 'text-yellow-700' : 'text-yellow-600'
            }`}>
            {data.required_role}
          </div>
          {data.conditions && (
            <div className={`text-xs mt-1 ${isCompleted ? 'text-yellow-800' : 'text-yellow-700'
              }`}>
              {data.conditions.length} condições
            </div>
          )}
        </div>
      </div>
      <Handle type="source" id="left-output" position={Position.Left} style={{
        transform: 'rotate(45deg) translate(-50%, 50%)',
        background: '#10b981', borderRadius: '50%'
      }} />
      <Handle type="source" id="right-output" position={Position.Right} style={{
        transform: 'rotate(45deg) translate(50%, -50%)',
        background: '#ef4444', borderRadius: '50%'
      }} />
    </div>
  );
};

const EndNode = ({ data }: { data: any }) => {
  const isCompleted = data.isCompleted;
  const isCurrent = data.isCurrent;

  const getEndColor = (endType: string) => {
    if (isCompleted) {
      switch (endType) {
        case 'success': return 'bg-green-200 border-green-400 text-green-900';
        case 'rejection': return 'bg-red-200 border-red-400 text-red-900';
        default: return 'bg-gray-200 border-gray-400 text-gray-900';
      }
    }
    switch (endType) {
      case 'success': return 'bg-green-100 border-green-300 text-green-800';
      case 'rejection': return 'bg-red-100 border-red-300 text-red-800';
      default: return 'bg-gray-100 border-gray-300 text-gray-800';
    }
  };

  const getEndIcon = (endType: string) => {
    switch (endType) {
      case 'success': return '✅';
      case 'rejection': return '❌';
      default: return '⏹️';
    }
  };

  return (
    <div className={`border-2 rounded-full shadow-md w-40 h-40 flex flex-col items-center justify-center text-center gap-1 relative ${getEndColor(data.end_type)} ${isCurrent ? 'ring-4 ring-blue-400 ring-offset-2' : ''
      }`}>
      <Handle type="target" position={Position.Top} />
      {isCurrent && (
        <div className="absolute -top-8 left-1/2 transform -translate-x-1/2 bg-blue-600 text-white text-xs font-bold px-3 py-1 rounded-full shadow-lg whitespace-nowrap">
          ATUAL
        </div>
      )}
      {isCompleted && (
        <div className="absolute -top-2 -right-2 bg-green-600 text-white rounded-full w-6 h-6 flex items-center justify-center text-sm">
          ✓
        </div>
      )}
      <div className="text-2xl">{getEndIcon(data.end_type)}</div>
      <div className="font-bold text-sm">{data.name}</div>
      <div className="text-xs">{data.required_role}</div>
    </div>
  );
};

const nodeTypes: NodeTypes = { start: StartNode, task: TaskNode, gateway: GatewayNode, end: EndNode };

// ---------------- Função Layout ----------------
const calculateLayout = (nodes: Node[], edges: Edge[]) => {
  const visited = new Set<string>();
  const positioned = new Map<string, { x: number; y: number }>();
  const LEVEL_HEIGHT = 200, NODE_SPACING = 220, START_X = 400, START_Y = 50;
  const startNode = nodes.find(node => node.type === 'start');
  if (!startNode) return nodes;
  const levels: string[][] = [];
  const queue = [{ id: startNode.id, level: 0 }];

  while (queue.length > 0) {
    const { id, level } = queue.shift()!;
    if (visited.has(id)) continue;
    visited.add(id);
    if (!levels[level]) levels[level] = [];
    levels[level].push(id);
    edges.filter(e => e.source === id).forEach(e => {
      if (!visited.has(e.target)) queue.push({ id: e.target, level: level + 1 });
    });
  }
  levels.forEach((nodesAtLevel, level) => {
    const totalWidth = (nodesAtLevel.length - 1) * NODE_SPACING;
    const startX = START_X - totalWidth / 2;
    nodesAtLevel.forEach((nodeId, index) => {
      positioned.set(nodeId, { x: startX + (index * NODE_SPACING), y: START_Y + (level * LEVEL_HEIGHT) });
    });
  });
  return nodes.map(n => positioned.has(n.id) ? { ...n, position: positioned.get(n.id)! } : n);
};

// ---------------- Função para gerar nodes e edges ----------------
const generateNodesAndEdges = (
  steps: WorkflowStep[],
  currentStepId?: string,
  completedStepIds?: string[]
): { nodes: Node[]; edges: Edge[] } => {
  const stepsWithIds = steps.map((step, idx) => ({
    ...step,
    id: step.id || `temp-${idx}`,
    step_number: step.step_number || idx + 1
  }));

  const stepNumberToId = new Map(stepsWithIds.map(s => [s.step_number, s.id]));
  const completedSet = new Set(completedStepIds || []);

  // nodes iniciais (posição 0,0 — layout será calculado depois)
  const nodes: Node[] = stepsWithIds.map(step => ({
    id: step.id!,
    type: step.step_type,
    position: { x: 0, y: 0 },
    data: {
      name: step.name || 'Sem nome',
      required_role: step.required_role || 'Não definido',
      action_type: step.action_type,
      timeout_hours: step.timeout_hours,
      conditions: step.metadata?.conditions,
      end_type: step.metadata?.end_type || 'success',
      description: step.metadata?.description,
      isCompleted: completedSet.has(step.id),
      isCurrent: step.id === currentStepId
    }
  }));

  const edges: Edge[] = [];

  // Mapa id -> índice para decidir "volta" (back edge)
  const idToIndex = new Map(stepsWithIds.map((s, i) => [s.id, i]));

  // Helper para adicionar edge, decidindo handles baseado no índice (backwards se targetIndex < sourceIndex)
  const addEdge = (
    sourceId: string,
    targetId: string,
    opts: {
      id?: string;
      style?: any;
      sourceHandle?: string;
      targetHandle?: string;
      animated?: boolean;
    } = {},
    label?: string,
    labelStyle?: any
  ) => {
    const sourceIndex = idToIndex.get(sourceId) ?? -1;
    const targetIndex = idToIndex.get(targetId) ?? -1;
    const isBackwards = targetIndex !== -1 && sourceIndex !== -1 && targetIndex < sourceIndex;

    // Defaults: se voltar para trás, usa lateral; se for normal, usa top/bottom (padrão — não setamos handle)
    const defaultSourceHandle = isBackwards ? 'left-output' : undefined;
    const defaultTargetHandle = isBackwards ? 'left-target' : undefined;

    const edgeBase: any = {
      id: opts.id ?? `${sourceId}-${targetId}`,
      source: sourceId,
      target: targetId,
      type: 'smoothstep',
      animated: opts.animated ?? !completedSet.has(sourceId),
      style: {
        strokeWidth: completedSet.has(sourceId) ? 3 : 2,
        opacity: completedSet.has(sourceId) ? 1 : 0.7,
        ...(opts.style || {})
      }
    };

    const sourceHandleToUse = opts.sourceHandle ?? defaultSourceHandle;
    const targetHandleToUse = opts.targetHandle ?? defaultTargetHandle;

    if (sourceHandleToUse) edgeBase.sourceHandle = sourceHandleToUse;
    if (targetHandleToUse) edgeBase.targetHandle = targetHandleToUse;

    if (label) edgeBase.label = label;
    if (labelStyle) edgeBase.labelStyle = labelStyle;

    edges.push(edgeBase as Edge);
  };

  // Percorre os steps e cria edges conforme sua lógica original, usando addEdge
  stepsWithIds.forEach((step, idx) => {
    const sourceId = step.id!;
    const isSourceCompleted = completedSet.has(sourceId);

    if (step.step_type === 'gateway' && step.metadata?.conditions) {
      step.metadata.conditions.forEach((condition, condIndex) => {
        const targetId = stepNumberToId.get(condition.next_step_number);
        if (targetId && targetId !== sourceId) {
          const isNegative = condition.label?.toLowerCase().includes('não') ||
            condition.label?.toLowerCase().includes('false') ||
            condition.label?.toLowerCase().includes('rejeit') ||
            condition.label?.toLowerCase().includes('inválid');

          addEdge(
            sourceId,
            targetId,
            {
              id: `${sourceId}-${targetId}-${condIndex}`,
              // Permitir que a condição force saída lateral específica (gateway já tem left-output/right-output)
              sourceHandle: condIndex === 0 ? 'left-output' : 'right-output',
              style: {
                stroke: isSourceCompleted ? (isNegative ? '#dc2626' : '#059669') : (isNegative ? '#ef4444' : '#10b981')
              },
              animated: !isSourceCompleted
            },
            condition.label || `${condition.field} ${condition.operator} ${condition.value}`,
            {
              fontSize: 12,
              fontWeight: 'bold',
              background: 'white',
              padding: '2px 6px',
              borderRadius: '4px',
              border: '1px solid #ccc'
            }
          );
        }
      });
    }
    else if (step.step_type !== 'end' && step.step_type !== 'gateway' && step.metadata?.next_step_number) {
      const targetId = stepNumberToId.get(step.metadata.next_step_number);
      if (targetId) {
        addEdge(
          sourceId,
          targetId,
          {
            id: `${sourceId}-${targetId}-custom`,
            style: { stroke: isSourceCompleted ? '#d97706' : '#fbbf24' },
            animated: !isSourceCompleted
          },
          'Customizado',
          {
            fontSize: 10,
            background: '#fef3c7',
            padding: '2px 4px',
            borderRadius: '3px'
          }
        );
      }
    }
    else if (step.step_type !== 'end' && step.step_type !== 'gateway') {
      const nextStep = stepsWithIds[idx + 1];
      if (nextStep) {
        const hasGatewayReference = stepsWithIds.some(
          s => s.step_type === 'gateway' &&
            s.metadata?.conditions?.some(c => stepNumberToId.get(c.next_step_number) === nextStep.id)
        );

        if (!hasGatewayReference) {
          addEdge(
            sourceId,
            nextStep.id!,
            { id: `${sourceId}-${nextStep.id}`, style: { stroke: isSourceCompleted ? '#374151' : '#6b7280' }, animated: !isSourceCompleted }
          );
        }
      }
    }
  });

  // Por fim, calcula layout (usa nodes e edges) e devolve nodes posicionados + edges
  return { nodes: calculateLayout(nodes, edges), edges };
};


// ---------------- Preview ----------------
export default function WorkflowFlowPreview({
  steps,
  currentStepId,
  completedStepIds,
  highlightCurrent = true
}: WorkflowFlowPreviewProps) {
  const { nodes: calculatedNodes, edges: calculatedEdges } = useMemo(() => {
    if (!steps.length) {
      return { nodes: [], edges: [] };
    }
    return generateNodesAndEdges(steps, currentStepId, completedStepIds);
  }, [steps, currentStepId, completedStepIds]);

  const [nodes, setNodes, onNodesChange] = useNodesState(calculatedNodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(calculatedEdges);

  useEffect(() => {
    setNodes(calculatedNodes);
    setEdges(calculatedEdges);
  }, [calculatedNodes, calculatedEdges, setNodes, setEdges]);

  if (!steps.length) {
    return (
      <div className="w-full h-64 bg-gray-50 border-2 border-dashed border-gray-300 rounded-lg flex items-center justify-center">
        <div className="text-center text-gray-500">
          <div className="text-4xl mb-2">📋</div>
          <p>Adicione steps para visualizar o fluxo</p>
        </div>
      </div>
    );
  }

  const completedCount = completedStepIds?.length || 0;
  const totalCount = steps.length;
  const progressPercentage = totalCount > 0 ? Math.round((completedCount / totalCount) * 100) : 0;

  return (
    <div className="w-full">
      {/* Barra de Progresso */}
      {highlightCurrent && (completedCount > 0 || currentStepId) && (
        <div className="mb-4 bg-white p-4 rounded-lg border">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-medium text-gray-700">
              Progresso do Ticket
            </span>
            <span className="text-sm font-bold text-blue-600">
              {completedCount} de {totalCount} steps ({progressPercentage}%)
            </span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className="bg-blue-600 h-2 rounded-full transition-all duration-500"
              style={{ width: `${progressPercentage}%` }}
            />
          </div>
        </div>
      )}

      {/* Fluxo */}
      <div className="h-96 bg-white border rounded-lg overflow-hidden">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          nodeTypes={nodeTypes}
          connectionMode={ConnectionMode.Loose}
          fitView
          fitViewOptions={{ padding: 0.2 }}
          minZoom={0.2}
          maxZoom={2}
          defaultViewport={{ x: 0, y: 0, zoom: 0.8 }}
          nodesDraggable={true} // permite arrastar
        >
          <Controls position="bottom-right" />
          <Background color="#aaa" gap={16} />
        </ReactFlow>
      </div>
    </div>
  );
}