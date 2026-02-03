// utils/normalizeWorkflow.ts
export type ApiCondition = {
  field: string;
  operator: string;
  value: any;
  next_step_number: number;
  label?: string;
};

export type ApiStep = {
  id?: string;                 // UUID opcional vindo do backend
  step_number: number;
  name: string;
  action_type: 'manual' | 'automatic';
  required_role: string;
  timeout_hours?: number | null;
  step_type: 'start' | 'task' | 'gateway' | 'end';
  description?: string | null;
  end_type?: 'success' | 'rejection' | 'terminate';
  conditions?: ApiCondition[];           // pode vir no nível raiz
  extra_data?: { conditions?: ApiCondition[] } | null; // ou aninhado em extra_data
  // futurível:
  next_step_number?: number;   // se quiser modelar transição explícita para tasks
};

export type WorkflowStep = {
  step_number: number;
  name: string;
  action_type: 'manual' | 'automatic';
  required_role: string;
  timeout_hours?: number;
  step_type: 'start' | 'task' | 'gateway' | 'end';
  metadata?: {
    description?: string;
    end_type?: 'success' | 'rejection' | 'terminate';
    conditions?: ApiCondition[];
    next_step_number?: number;
  };
};

export function normalizeApiToSteps(input: { steps: ApiStep[] } | ApiStep[]): WorkflowStep[] {
  const steps = Array.isArray(input) ? input : input.steps;
  return steps.map((s) => ({
    step_number: s.step_number,
    name: s.name,
    action_type: s.action_type,
    required_role: s.required_role,
    timeout_hours: s.timeout_hours ?? undefined,
    step_type: s.step_type,
    metadata: {
      description: s.description ?? undefined,
      end_type: s.end_type ?? undefined,
      conditions: s.conditions ?? s.extra_data?.conditions ?? undefined,
      next_step_number: s.next_step_number ?? undefined,
    },
  }))
};
