import { AGENT_NAMES } from "../../types";

export const AGENT_LABELS: Record<string, string> = {
  planner: "Planner",
  data_intelligence: "Data Intel",
  knowledge: "Knowledge",
  simulation: "Simulation",
  risk_assessment: "Risk",
  optimization: "Optimize",
  executive_report: "Exec Report",
};

/**
 * The signature element: a live schematic of the actual 7-agent LangGraph
 * pipeline (planner -> data_intelligence -> knowledge -> simulation ->
 * risk_assessment -> optimization -> executive_report), matching
 * backend/app/ai/graph.py's AGENT_REGISTRY exactly. A pulse travels the
 * line to suggest an always-running decision loop, not a static diagram.
 */
export function PipelineSchematic() {
  const n = AGENT_NAMES.length;
  const width = 900;
  const height = 160;
  const stepX = width / (n - 1);
  const y = height / 2;

  return (
    <svg
      viewBox={`0 0 ${width} ${height}`}
      className="w-full h-auto"
      role="img"
      aria-label="TwinOps AI's seven-agent decision pipeline: Planner, Data Intelligence, Knowledge, Simulation, Risk Assessment, Optimization, Executive Report"
    >
      <line
        x1={0}
        y1={y}
        x2={width}
        y2={y}
        stroke="#2B3648"
        strokeWidth={2}
      />
      <line
        x1={0}
        y1={y}
        x2={width}
        y2={y}
        stroke="#4FD1C5"
        strokeWidth={2}
        strokeDasharray="10 14"
        className="animate-pulseline"
      />
      {AGENT_NAMES.map((name, i) => {
        const x = i * stepX;
        const isLast = i === n - 1;
        return (
          <g key={name}>
            <circle
              cx={x}
              cy={y}
              r={isLast ? 9 : 7}
              fill={isLast ? "#F2A73B" : "#0E1420"}
              stroke={isLast ? "#F2A73B" : "#4FD1C5"}
              strokeWidth={2}
              className="animate-nodepulse"
              style={{ animationDelay: `${i * 0.3}s` }}
            />
            <text
              x={x}
              y={y - 22}
              textAnchor="middle"
              className="fill-fog font-mono"
              fontSize="11"
            >
              {String(i).padStart(2, "0")}
            </text>
            <text
              x={x}
              y={y + 34}
              textAnchor="middle"
              className={isLast ? "fill-amber" : "fill-paper"}
              fontSize="13"
              fontFamily="'IBM Plex Sans', sans-serif"
              fontWeight={isLast ? 600 : 500}
            >
              {AGENT_LABELS[name]}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
