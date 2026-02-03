import React, { useEffect, useRef } from "react";
import BpmnViewer from "bpmn-js/lib/NavigatedViewer";

interface BPMNViewerProps {
  xml: string;
}

export default function BPMNViewer({ xml }: BPMNViewerProps) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const viewer = new BpmnViewer({
      container: containerRef.current!,
    });

    viewer.importXML(xml).then(() => {
      viewer.get("canvas").zoom("fit-viewport");
    }).catch(err => {
      console.error("Erro ao carregar BPMN:", err);
    });

    return () => viewer.destroy();
  }, [xml]);

  return <div ref={containerRef} style={{ width: "100%", height: "600px" }} />;
}
