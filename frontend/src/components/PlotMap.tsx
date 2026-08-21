import "leaflet/dist/leaflet.css";
import { CircleMarker, MapContainer, Popup, TileLayer } from "react-leaflet";
import type { Plot } from "../types/domain";

interface Props {
  plots: Plot[];
  selectedPlotId: string;
  onSelect: (plotId: string) => void;
}

function colorFor(plot: Plot) {
  if (plot.recap_practice) return "#2f855a";
  if (plot.management_practice.includes("conventional")) return "#b7791f";
  return "#2b6cb0";
}

export function PlotMap({ plots, selectedPlotId, onSelect }: Props) {
  return (
    <div className="map-shell">
      <MapContainer center={[45.2, 1.2]} zoom={5} scrollWheelZoom={false} className="map">
        <TileLayer attribution="&copy; OpenStreetMap contributors" url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
        {plots.map((plot) => (
          <CircleMarker
            key={plot.plot_id}
            center={[plot.latitude, plot.longitude]}
            radius={plot.plot_id === selectedPlotId ? 12 : 8}
            pathOptions={{ color: colorFor(plot), fillColor: colorFor(plot), fillOpacity: 0.72, weight: plot.plot_id === selectedPlotId ? 3 : 1 }}
            eventHandlers={{ click: () => onSelect(plot.plot_id) }}
          >
            <Popup>
              <strong>{plot.plot_id}</strong>
              <br />
              {plot.region}
              <br />
              {plot.crop_type}, {plot.area_ha} ha
            </Popup>
          </CircleMarker>
        ))}
      </MapContainer>
    </div>
  );
}
