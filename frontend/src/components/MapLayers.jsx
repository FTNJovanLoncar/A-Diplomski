import {
  Marker,
  Popup,
  Polyline
} from "react-leaflet";
import L from "leaflet";
import axios from "axios";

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

//---------------------------------------------------"./MapIcons";





export default function MapLayers({
  buildings = [],
  substations = [],
  connections = [],
  substationConnections = [],
  currentMode,
  generateNetwork,
  getSubstationIcon
}) {

  return (
    <>
//----------------Prikaz zgrada----------------
    {buildings.map((b) => (
        <Marker
          key={b.id}
          position={[b.lat, b.lng]}
        >
          <Popup>
            <strong>
              Zgrada #{b.id}
            </strong>

            <br />
            Tip: {b.type}

            <br />
            Površina:
            {" "}
            {b.surface_area}
            {" "}m²

            <br />
            Spratova:
            {" "}
            {b.levels}

            <br />
            Visina:
            {" "}
            {b.height}
            {" "}m

            <br />
            Potrošnja:
            {" "}
            {b.power_kw}
            {" "}kW
          </Popup>
        </Marker>
      ))}
//----------------Prikaz zgrada----------------

//----------------Trafostanice----------------
      {substations?.map((s) => (
      <Marker
      key={`${s.id}-${s.current_load_kw}-${s.status}`}
      position={[
        s.lat,
        s.lng
      ]}
      icon={
        getSubstationIcon(s)
      }

        eventHandlers={{
          click: async () => {

            await axios.post(
              `http://127.0.0.1:8000/toggle-substation/${currentMode}/${s.id}`
            );

            generateNetwork(
              currentMode
            );
          }
        }}
      >
        <Popup>
          Trafostanica #{s.id}
          <br />
          Kapacitet: {s.capacity_kw} kW
          <br />
          Opterećenje: {s.current_load_kw} kW
          <br />
          Status: {s.status}
        </Popup>
      </Marker>
    ))}
    //----------------Trafostanice----------------

    //----------------Prikaz mreže----------------
      {connections?.map((c, i) => (
      <Polyline
        key={i}
        positions={[
          [c.consumer.lat, c.consumer.lng],
          [c.substation.lat, c.substation.lng],
        ]}
        pathOptions={{
          color: "black",
          weight: 2,
          opacity: 0.6,
        }}
      />
    ))}
//----------------Prikaz mreže----------------

//----------------Trafostanice međusobno----------------

      {substationConnections.map(
        (c, i) => (
          <Polyline
            key={`ts-${i}`}
            positions={[
              [c.from.lat, c.from.lng],
              [c.to.lat, c.to.lng]
            ]}
            pathOptions={{
              color: "blue",
              weight: 2,
              opacity: 0.8,
              dashArray: "8, 8"
            }}
          />
        )
      )}

//----------------Trafostanice međusobno----------------


    </>
  );
}