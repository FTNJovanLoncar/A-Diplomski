import axios from "axios";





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
        top: 10,
        left: 50,
        display: "flex",
        flexDirection: "row",
        gap: "8px"
      }}
    >


      <button onClick={reloadBuildings}>
        Učitaj zgrade
      </button>

      {/* SUBSTATIONS */}
      <button onClick={generateSubstations}>
        Generiši trafostanice
      </button>

      {/* NETWORK */}
      <button onClick={() => generateNetwork("automatic")}>
        AUTO mreža
      </button>

      <button onClick={() => generateNetwork("manual")}>
        MANUAL mreža
      </button>

      {/* MANUAL MODE */}
      <button
        onClick={() => setManualMode(!manualMode)}
        style={{
          background: manualMode ? "lightgreen" : "white"
        }}
      >
        {manualMode ? "Manual ON" : "Dodaj TS ručno"}
      </button>



      {/* NETWORK EVENTS */}
      <button onClick={toggleOutage} style={{ background: "#ffb3b3" }}>
        Simuliraj kvar TS
      </button>

      <button onClick={restoreSubstations} style={{ background: "#b3ffb3" }}>
        Vrati sve TS
      </button>

      <button onClick={increaseLoad} style={{ background: "#ffe599" }}>
        Povećaj load
      </button>

      <button onClick={resetLoad} style={{ background: "#d9ead3" }}>
        Reset load
      </button>

      {/* ANALYSIS */}
      <button onClick={analyzeDFS}>
        DFS analiza
      </button>

      <button onClick={runBFS}>
        BFS analiza
      </button>

      <button onClick={runMST}>
        MST analiza
      </button>

      {/* COMPARE */}
      <button onClick={compareNetworks}>
        Uporedi mreže
      </button>

      <button
      onClick={() =>
        window.open(
          "http://127.0.0.1:8000/export-report",
          "_blank"
        )
      }
    >
      Export PDF
    </button>


    </div>
  );
}