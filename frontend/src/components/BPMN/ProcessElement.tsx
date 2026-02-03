// components/BPMN/ProcessElement.tsx
import React from "react";
import clsx from "clsx";

interface Props {
  type: "start" | "task" | "gateway" | "end";
  x: number;
  y: number;
  label: string;
}

const ProcessElement: React.FC<Props> = ({ type, x, y, label }) => {
  return (
    <div
      className={clsx(
        "absolute px-4 py-2 shadow-md cursor-move text-center min-w-[120px]",
        {
          "rounded-full bg-green-500 text-white border-2 border-green-700": type === "start",
          "rounded bg-blue-500 text-white": type === "task",
          "bg-yellow-500 text-white rotate-45": type === "gateway",
          "rounded-full bg-red-500 text-white border-2 border-red-700": type === "end",
        }
      )}
      style={{ top: y, left: x }}
    >
      <div className={type === "gateway" ? "-rotate-45" : ""}>{label}</div>
    </div>
  );
};

export default ProcessElement;
