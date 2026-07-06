import axios from "axios";


const buttonStyle = {
  padding: "10px 16px",
  border: "none",
  borderRadius: "10px",
  background: "#2563eb",
  color: "white",
  fontWeight: "600",
  cursor: "pointer",
  boxShadow: "0 2px 6px rgba(0,0,0,0.2)",
  transition: "all 0.2s ease",
  fontSize: "14px"
};

const dangerButton = {
  ...buttonStyle,
  background: "#dc2626"
};

const successButton = {
  ...buttonStyle,
  background: "#16a34a"
};

const warningButton = {
  ...buttonStyle,
  background: "#f59e0b"
};

const secondaryButton = {
  ...buttonStyle,
  background: "#64748b"
};


export default function ControlPanel({
  setManualMode,
  manualMode,


  setBuildings,
  currentMode,
  generateNetwork,

  compareNetworks,

  analyzeDFS,
  runBFS,
  runMST,

  generateSubstations,
  increaseLoad,
  resetLoad,
  toggleOutage,
  restoreSubstations,
  reloadBuildings

}) {
  return (
    <div
      style={{
        position: "absolute",
        zIndex: 1000,
        top: 15,
        left: 50,
        display: "flex",
        flexWrap: "wrap",
        gap: "10px",
        padding: "12px",
        background: "rgba(255,255,255,0.95)",
        borderRadius: "12px",
        boxShadow: "0 4px 15px rgba(0,0,0,0.15)",
        maxWidth: "1400px"
      }}
    >


      <button style={buttonStyle} onClick={reloadBuildings}>
        Učitaj zgrade
      </button>

      <button style={buttonStyle} onClick={generateSubstations}>
        Generiši trafostanice
      </button>

      <button
        style={successButton}
        onClick={() => generateNetwork("automatic")}
      >
        AUTO mreža
      </button>

      <button
        style={secondaryButton}
        onClick={() => generateNetwork("manual")}
      >
        MANUAL mreža
      </button>

      <button
        onClick={() => setManualMode(!manualMode)}
        style={{
          ...buttonStyle,
          background: manualMode ? "#22c55e" : "#6b7280"
        }}
      >
        {manualMode ? "Manual ON" : "Dodaj TS ručno"}
      </button>

      <button
        style={dangerButton}
        onClick={toggleOutage}
      >
        Simuliraj kvar TS
      </button>

      <button
        style={successButton}
        onClick={restoreSubstations}
      >
        Vrati sve TS
      </button>

      <button
        style={warningButton}
        onClick={increaseLoad}
      >
        Povećaj load
      </button>

      <button
        style={successButton}
        onClick={resetLoad}
      >
        Reset load
      </button>

      <button
        style={secondaryButton}
        onClick={analyzeDFS}
      >
        DFS analiza
      </button>

      <button
        style={secondaryButton}
        onClick={runBFS}
      >
        BFS analiza
      </button>

      <button
        style={secondaryButton}
        onClick={runMST}
      >
        MST analiza
      </button>

      <button
        style={buttonStyle}
        onClick={compareNetworks}
      >
        Uporedi mreže
      </button>

      <button
        style={successButton}
        onClick={() =>
          window.open(
            "http://127.0.0.1:8000/export-report",
            "_blank"
          )
        }
      >
        Export PDF
      </button>

      <button
        style={successButton}
        onClick={() =>
          window.open(
            "http://127.0.0.1:8000/export-network-failure-report",
            "_blank"
          )
        }
      >
        Export CSV kvara
      </button>


    </div>
  );
}