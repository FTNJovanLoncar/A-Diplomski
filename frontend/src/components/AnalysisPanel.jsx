export default function AnalysisPanel({
  dfsAnalysis,
  bfsAnalysis,
  mstAnalysis
}) {
  return (
    <>
      {/* DFS */}
      {dfsAnalysis && (
        <div style={panelStyle(200)}>
          <h3>DFS analiza</h3>

          <p>Algoritam: {dfsAnalysis.algorithm}</p>
          <p>Povezana mreža: {dfsAnalysis.connected ? "DA" : "NE"}</p>

          <p>
            Komponente: {dfsAnalysis.components}
          </p>

          <p>
            Posećeni čvorovi:{" "}
            {dfsAnalysis.visited_nodes} / {dfsAnalysis.total_nodes}
          </p>

          <p>
            Dosegnutost: {dfsAnalysis.reachability_percent}%
          </p>

          <p>
            Vreme: {dfsAnalysis.execution_time_ms} ms
          </p>

          <p>
            Maks. dubina: {dfsAnalysis.max_depth}
          </p>

          <p>
            Izolovani čvorovi: {dfsAnalysis.isolated_nodes.length}
          </p>

          {dfsAnalysis.isolated_nodes.length > 0 && (
            <ul>
              {dfsAnalysis.isolated_nodes.map((n, i) => (
                <li key={i}>{n}</li>
              ))}
            </ul>
          )}

          <details>
            <summary>Redosled obilaska</summary>
            <div style={{ maxHeight: 120, overflow: "auto" }}>
              {dfsAnalysis.traversal_order.map((n, i) => (
                <div key={i}>
                  {i + 1}. {n}
                </div>
              ))}
            </div>
          </details>
        </div>
      )}

      {/* BFS */}
      {bfsAnalysis && (
        <div style={panelStyle(480)}>
          <h3>BFS analiza</h3>

          <p>Algoritam: {bfsAnalysis.algorithm}</p>
          <p>Povezana mreža: {bfsAnalysis.connected ? "DA" : "NE"}</p>

          <p>Komponente: {bfsAnalysis.components}</p>

          <p>
            Posećeni čvorovi: {bfsAnalysis.visited_nodes} /{" "}
            {bfsAnalysis.total_nodes}
          </p>

          <p>
            Dosegnutost: {bfsAnalysis.reachability_percent}%
          </p>

          <p>
            Vreme: {bfsAnalysis.execution_time_ms} ms
          </p>

          <p>
            Maks. nivo: {bfsAnalysis.max_level}
          </p>

          <p>
            Izolovani čvorovi: {bfsAnalysis.isolated_nodes.length}
          </p>

          {bfsAnalysis.isolated_nodes.length > 0 && (
            <ul>
              {bfsAnalysis.isolated_nodes.map((n, i) => (
                <li key={i}>{n}</li>
              ))}
            </ul>
          )}

          <details>
            <summary>Redosled obilaska</summary>
            <div style={{ maxHeight: 120, overflow: "auto" }}>
              {bfsAnalysis.traversal_order.map((n, i) => (
                <div key={i}>
                  {i + 1}. {n}
                </div>
              ))}
            </div>
          </details>
        </div>
      )}

      {/* MST */}
      {mstAnalysis && (
        <div style={panelStyle(760)}>
          <h3>MST analiza</h3>

          <p>Algoritam: {mstAnalysis.algorithm}</p>
          <p>Povezana mreža: {mstAnalysis.connected ? "DA" : "NE"}</p>

          <p>Komponente: {mstAnalysis.components}</p>

          <p>Original edges: {mstAnalysis.original_edges}</p>
          <p>MST edges: {mstAnalysis.mst_edges}</p>
          <p>Uklonjene veze: {mstAnalysis.removed_edges}</p>

          <p>Ukupna težina: {mstAnalysis.total_weight}</p>

          <p>Vreme: {mstAnalysis.execution_time_ms} ms</p>

          <p>Čvorovi: {mstAnalysis.mst_nodes}</p>
        </div>
      )}
    </>
  );
}

// helper za styling (bitno da ne dupliraš code)
const panelStyle = (left) => ({
  position: "absolute",
  zIndex: 1000,
  top: 320,
  left,
  background: "white",
  padding: "12px",
  border: "1px solid black",
  borderRadius: "8px",
  minWidth: "260px",
  fontSize: "13px"
});