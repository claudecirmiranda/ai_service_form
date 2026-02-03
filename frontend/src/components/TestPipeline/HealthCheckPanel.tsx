//src\components\TestPipeline\HealthCheckPanel.tsx
import { useState } from "react";
import { getHealth } from "../../services/api";

export default function HealthCheckPanel() {
  const [status, setStatus] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const handleCheck = async () => {
    try {
      setLoading(true);
      const result = await getHealth();
      setStatus(result);
    } catch (err) {
      setStatus({ error: "Falha ao conectar com o serviço" });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      <button
        onClick={handleCheck}
        className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600"
      >
        {loading ? "Verificando..." : "Rodar Health Check"}
      </button>

      {status && (
        <pre className="bg-gray-100 p-4 rounded-lg overflow-auto">
          {JSON.stringify(status, null, 2)}
        </pre>
      )}
    </div>
  );
}
