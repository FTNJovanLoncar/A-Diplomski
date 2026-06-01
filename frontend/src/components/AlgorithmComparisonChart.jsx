import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  ResponsiveContainer
} from "recharts";

import MapView from "./MapView";

export default function AlgorithmComparisonChart({
  dfsAnalysis,
  bfsAnalysis,
  mstAnalysis,
  onClose
}) {
  if (!dfsAnalysis || !bfsAnalysis || !mstAnalysis) return null;

  const rawData = [
  {
    metric: "components",
    DFS: dfsAnalysis.components || 0,
    BFS: bfsAnalysis.components || 0,
    MST: mstAnalysis.components || 0
  },
  {
    metric: "time(ms)",
    DFS: dfsAnalysis.execution_time_ms || 0,
    BFS: bfsAnalysis.execution_time_ms || 0,
    MST: mstAnalysis.execution_time_ms || 0
  },
  {
    metric: "visited",
    DFS: dfsAnalysis.visited_nodes || 0,
    BFS: bfsAnalysis.visited_nodes || 0,
    MST: mstAnalysis.mst_nodes || 0
  },
  {
    metric: "edges",
    DFS: dfsAnalysis.edges || 0,
    BFS: bfsAnalysis.edges || 0,
    MST: mstAnalysis.mst_edges || 0
  },
  {
    metric: "max_depth",
    DFS: dfsAnalysis.max_depth || 0,
    BFS: 0,
    MST: 0
  },
  {
    metric: "max_level",
    DFS: 0,
    BFS: bfsAnalysis.max_level || 0,
    MST: 0
  },
  {
    metric: "total_weight",
    DFS: 0,
    BFS: 0,
    MST: mstAnalysis.total_weight || 0
  }
];

const data = rawData.map((row) => {
  const maxValue = Math.max(
    row.DFS,
    row.BFS,
    row.MST,
    1
  );

  return {
    metric: row.metric,

    DFS:
      (row.DFS / maxValue) * 100,

    BFS:
      (row.BFS / maxValue) * 100,

    MST:
      (row.MST / maxValue) * 100,

    realDFS: row.DFS,
    realBFS: row.BFS,
    realMST: row.MST
  };
});

  return (
    <div
  style={{
    position: "absolute",
    top: 20,
    right: 20,
    zIndex: 1000,
    background: "white",
    padding: "15px",
    borderRadius: "10px",
    boxShadow:
      "0 0 10px rgba(0,0,0,0.2)"
  }}
>

  <button
    onClick={onClose}
    style={{
      position: "absolute",
      top: 10,
      right: 10,
      border: "none",
      background: "#ffb3b3",
      cursor: "pointer",
      padding: "6px 10px",
      borderRadius: "6px"
    }}
  >
    X
  </button>

    

      <h3>DFS vs BFS vs MST</h3>

      <ResponsiveContainer width={500} height={300}>
        <BarChart data={data}>
          <XAxis dataKey="metric" />
          <YAxis
            domain={[0, 100]}
            tickFormatter={(v) => `${v}%`}
            />
          <Tooltip
            formatter={(value, name, props) => {
                const row = props.payload;

                if (name === "DFS") {
                return [row.realDFS, "DFS"];
                }

                if (name === "BFS") {
                return [row.realBFS, "BFS"];
                }

                return [row.realMST, "MST"];
            }}
            />
          <Legend />

          <Bar dataKey="DFS" fill="#8884d8" />
          <Bar dataKey="BFS" fill="#82ca9d" />
          <Bar dataKey="MST" fill="#ff7300" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}