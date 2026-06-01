import {
  MapContainer,
  TileLayer,
  useMap,
  useMapEvents,
} from "react-leaflet";

import { useEffect, useState } from "react";
import axios from "axios";
import L from "leaflet";

import ComparisonPanel from "./ComparisonPanel";
import MapLayers from "./MapLayers";
import ControlPanel from "./ControlPanel";
import AnalysisPanel from "./AnalysisPanel";
import AlgorithmComparisonChart from "./AlgorithmComparisonChart";

import "leaflet/dist/leaflet.css";
import "leaflet-draw/dist/leaflet.draw.css";
import "leaflet-draw";

//---------------------------------------------------

const greenIcon = new L.Icon({
  iconUrl:
    "https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-green.png",
  shadowUrl:
    "https://unpkg.com/leaflet@1.7.1/dist/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});

const yellowIcon = new L.Icon({
  iconUrl:
    "https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-gold.png",
  shadowUrl:
    "https://unpkg.com/leaflet@1.7.1/dist/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});

const redIcon = new L.Icon({
  iconUrl:
    "https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-red.png",
  shadowUrl:
    "https://unpkg.com/leaflet@1.7.1/dist/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});

const blackIcon =
  new L.Icon({
    iconUrl:
      "https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-black.png",

    shadowUrl:
      "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",

    iconSize:
      [25, 41],

    iconAnchor:
      [12, 41]
});

//---------------------------------------------------


function getSubstationIcon(s) {

  if (s.offline) {
    return blackIcon;
  }

  const load =
    (s.current_load_kw /
      s.capacity_kw) *
    100;

  if (load < 70)
    return greenIcon;

  if (load < 100)
    return yellowIcon;

  return redIcon;
}

//---------------------------------------------------
//------Crtanje regiona na mapi i dohvatanje koordinata-------

function DrawController({ onRegionSelected }) {
  const map = useMap();

  useEffect(() => {
    const drawnItems = new L.FeatureGroup();
    map.addLayer(drawnItems);

    const drawControl = new L.Control.Draw({
      draw: {
      rectangle: {
        shapeOptions: {
          color: "#3388ff",
        },
        showArea: false,
      },

      polygon: false,
      circle: false,
      marker: false,
      polyline: false,
      circlemarker: false,
      },

      edit: {
        featureGroup: drawnItems,
        remove: true,
      },
    });

    map.addControl(drawControl);

    const onCreated = (e) => {
      const layer = e.layer;

      drawnItems.clearLayers();
      drawnItems.addLayer(layer);

      const bounds = layer.getBounds();

      const region = {
        north: bounds.getNorth(),
        south: bounds.getSouth(),
        east: bounds.getEast(),
        west: bounds.getWest(),
      };

      console.log("CREATED:", region);

      onRegionSelected(region);
    };

    const onEdited = (e) => {
      e.layers.eachLayer((layer) => {
        const bounds = layer.getBounds();

        const region = {
          north: bounds.getNorth(),
          south: bounds.getSouth(),
          east: bounds.getEast(),
          west: bounds.getWest(),
        };

        console.log("EDITED:", region);

        onRegionSelected(region);
      });
    };

    map.on(L.Draw.Event.CREATED, onCreated);
    map.on(L.Draw.Event.EDITED, onEdited);

    return () => {
      map.off(L.Draw.Event.CREATED, onCreated);
      map.off(L.Draw.Event.EDITED, onEdited);

      map.removeControl(drawControl);
      map.removeLayer(drawnItems);
    };
  }, [map, onRegionSelected]);

  return null;
}

//------------------Manuelno dodavanje trafostanica----------------

function ManualSubstationController({
  manualMode,
  onSubstationAdded,
}) {

  useMapEvents({
    click: async (e) => {

      if (!manualMode) return;

      try {

        const response =
          await axios.post(
            "http://127.0.0.1:8000/manual-substation",
            {
              lat: e.latlng.lat,
              lng: e.latlng.lng,
            }
          );

        onSubstationAdded(
          response.data
        );

        console.log(
          "Manual TS:",
          response.data
        );

      } catch (err) {
        console.error(err);
      }
    },
  });

  return null;
}


//------------------Manuelno dodavanje trafostanica----------------


//-------------------------------------------------------
//-------------------Glavna komponenta-------------------

export default function MapView() {

//--------State------------------------------------------
  const [selectedRegion, setSelectedRegion] = useState(null);

  const [buildings, setBuildings] = useState([]);

  const [substations, setSubstations] = useState([]);

  const [connections, setConnections] = useState([]);

  const [manualMode, setManualMode] = useState(false);

  const [comparison, setComparison] = useState(null);

  const [substationConnections, setSubstationConnections] = useState([]);

  const [currentMode, setCurrentMode] = useState("automatic");

  const [dfsAnalysis, setDfsAnalysis] = useState(null);

  const [bfsAnalysis, setBfsAnalysis] = useState(null);

  const [mstAnalysis, setMstAnalysis] = useState(null);

  const [showChart, setShowChart] = useState(false);


//----------------State---------------------------------


//------------Funkcija za generisanje mreže----------------
  const generateNetwork = async (
  mode = "automatic"
) => {

  try {

    const networkRes =
      await axios.get(
        `http://127.0.0.1:8000/network/${mode}`
      );

    setConnections(
      networkRes.data.connections
    );

    setSubstations(
      networkRes.data.substations
    );

    setSubstationConnections(
      networkRes.data
        .substation_connections || []
    );

    setCurrentMode(mode);

    console.log(
      "NETWORK:",
      networkRes.data.connections
    );

    console.log(
      "SUBSTATIONS:",
      networkRes.data.substations
    );

  } catch (err) {
    console.error(err);
  }
};
//----------------Funkcija za generisanje mreže----------------

//-----------------Poredjenje AUTO i MANUAL--------------------

const compareNetworks =
  async () => {

  try {

    const response =
      await axios.get(
        "http://127.0.0.1:8000/compare-networks"
      );

    setComparison(
      response.data
    );

    console.log(
      response.data
    );

  } catch (err) {

    console.error(err);
  }
};


//----------------Ucitavanje zgrada----------------------------
  // poziv backend-a kad se promeni region
  useEffect(() => {
    if (!selectedRegion) return;

    const loadBuildings = async () => {
      try {
        const response = await axios.post(
          "http://127.0.0.1:8000/buildings",
          selectedRegion
        );

        console.log(
          "BUILDINGS:",
          response.data
        );

        setBuildings(response.data);
      } catch (err) {
        console.error(
          "Greška pri učitavanju zgrada:",
          err
        );
      }
    };

    loadBuildings();
  }, [selectedRegion]);


  const reloadBuildings = async () => {
  if (!selectedRegion) return;

  const res = await axios.post(
    "http://127.0.0.1:8000/buildings",
    selectedRegion
  );

  setBuildings(res.data);
};


//----------------Ucitavanje zgrada----------------------------






//----------------Funkcija za generisanje trafostanica----------------
const generateSubstations =
  async () => {
    try {
      const response =
        await axios.post(
          "http://127.0.0.1:8000/generate-substations"
        );

      setSubstations(
        response.data
      );

      console.log(
        response.data
      );
    } catch (err) {
      console.error(err);
    }
  };


//----------------Funkcija za generisanje trafostanica----------------






//----------------------DFS-------------------------------------------

const analyzeDFS =
  async () => {

  try {

    const res =
      await axios.get(
        "http://127.0.0.1:8000/analysis/dfs"
      );

    console.log(
      "DFS:",
      res.data
    );

    setDfsAnalysis(
      res.data
    );

    setShowChart(true);

  } catch (err) {

    console.error(err);
  }
};



//----------------------DFS-------------------------------------------

//----------------------BFS-------------------------------------------


const runBFS = async () => {
  try {
    const res = await axios.get(
      "http://127.0.0.1:8000/analysis/bfs"
    );

    setBfsAnalysis(res.data);

    setShowChart(true);

  } catch (err) {
    console.error(err);
  }
};



//----------------------BFS-------------------------------------------


const toggleOutage = async () => {
  try {
    await axios.post(
      `http://127.0.0.1:8000/random-outage/${currentMode}`
    );

    generateNetwork(currentMode);
  } catch (err) {
    console.error(err);
  }
};

const restoreSubstations = async () => {
  try {
    await axios.post(
      `http://127.0.0.1:8000/restore-substations/${currentMode}`
    );

    generateNetwork(currentMode);
  } catch (err) {
    console.error(err);
  }
};

const increaseLoad = async () => {
  try {
    await axios.post(
      "http://127.0.0.1:8000/random-load-increase"
    );

    const buildingsRes = await axios.get(
      "http://127.0.0.1:8000/buildings"
    );

    setBuildings(buildingsRes.data);

    generateNetwork(currentMode);
  } catch (err) {
    console.error(err);
  }
};

const resetLoad = async () => {
  try {
    await axios.post(
      "http://127.0.0.1:8000/reset-loads"
    );

    const buildingsRes = await axios.get(
      "http://127.0.0.1:8000/buildings"
    );

    setBuildings(buildingsRes.data);

    generateNetwork(currentMode);
  } catch (err) {
    console.error(err);
  }
};




//----------------------MST-------------------------------------------


const runMST = async () => {

  try {

    const res =
      await axios.get(
        "http://127.0.0.1:8000/analysis/mst"
      );

    setMstAnalysis(
      res.data
    );

    console.log(
      "MST:",
      res.data
    );

    setShowChart(true);

  } catch (err) {
    console.error(err);
  }
};



//----------------------MST-------------------------------------------




  return (
    <MapContainer
      center={[45.2551, 19.8452]}
      zoom={13}
      style={{
        height: "100vh",
        width: "100%",
      }}
    >

//----------------Buttoni---------------------------------------------
    <ControlPanel
  currentMode={currentMode}
  setManualMode={setManualMode}
  manualMode={manualMode}

  generateNetwork={generateNetwork}
  compareNetworks={compareNetworks}

  generateSubstations={generateSubstations}
  toggleOutage={toggleOutage}
  restoreSubstations={restoreSubstations}
  increaseLoad={increaseLoad}
  resetLoad={resetLoad}

  analyzeDFS={analyzeDFS}
  runBFS={runBFS}
  runMST={runMST}
/>


//----------------Buttoni---------------------------------------------

      <TileLayer
        attribution="&copy; OpenStreetMap contributors"
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />

      <DrawController
        onRegionSelected={
          setSelectedRegion
        }
      />

      <ManualSubstationController
      manualMode={
        manualMode
      }

      onSubstationAdded={
        (newStation) =>
          setSubstations(
            (prev) => [
              ...prev,
              newStation
            ]
          )
      }
    />


<MapLayers
  buildings={buildings}
  substations={substations}
  connections={connections}
  substationConnections={substationConnections}
  currentMode={currentMode}
  generateNetwork={generateNetwork}
  getSubstationIcon={getSubstationIcon}
/>


<ComparisonPanel comparison={comparison} />

    
//--------------------Prikaz rezultata DFS analize----------------

  <AnalysisPanel
  dfsAnalysis={dfsAnalysis}
  bfsAnalysis={bfsAnalysis}
  mstAnalysis={mstAnalysis}
/>

{showChart && (
  <AlgorithmComparisonChart
    dfsAnalysis={dfsAnalysis}
    bfsAnalysis={bfsAnalysis}
    mstAnalysis={mstAnalysis}
    onClose={() =>
      setShowChart(false)
    }
  />
)}


        </MapContainer>
      
      );
}