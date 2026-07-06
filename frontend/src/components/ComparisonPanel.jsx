export default function ComparisonPanel({ comparison }) {
  if (!comparison) return null;

  return (
    <div style={containerStyle}>
      <h2>AUTO vs MANUAL</h2>

      <table>
        <thead>
          <tr>
            <th>Metrika</th>
            <th>AUTO</th>
            <th>MANUAL</th>
          </tr>
        </thead>

        <tbody>
          <tr>
            <td>Broj TS</td>
            <td>{comparison.automatic.substation_count}</td>
            <td>{comparison.manual.substation_count}</td>
          </tr>

          <tr>
            <td>Ukupno opterećenje</td>
            <td>{comparison.automatic.total_load_kw} kW</td>
            <td>{comparison.manual.total_load_kw} kW</td>
          </tr>

          <tr>
            <td>Preopterećene TS</td>
            <td>{comparison.automatic.overloaded_count}</td>
            <td>{comparison.manual.overloaded_count}</td>
          </tr>

          <tr>
            <td>Avg udaljenost</td>
            <td>{comparison.automatic.average_distance}</td>
            <td>{comparison.manual.average_distance}</td>
          </tr>

          <tr>
            <td>Max load</td>
            <td>{comparison.automatic.max_load_kw} kW</td>
            <td>{comparison.manual.max_load_kw.toFixed(3)} kW</td>
          </tr>
        </tbody>
      </table>
    </div>
  );
}

const containerStyle = {
  position: "absolute",
  top: 550,
  left: 20,
  zIndex: 1000,
  background: "white",
  padding: 20,
  borderRadius: 10,
  boxShadow: "0 0 10px rgba(0,0,0,0.2)",
  width: 500
};