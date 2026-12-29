const ids = ["vehicle01", "vehicle02", "vehicle03"];
const fields = [
 ["temperature_c","Cargo temperature"," °C"],["setpoint_c","Target"," °C"],
 ["humidity_percent","Humidity"," %"],["shock_g","Shock"," g"],["latitude","Latitude",""],
 ["longitude","Longitude",""],["speed_kmh","Speed"," km/h"],["door_open","Door",""],
 ["refrigeration_active","Refrigeration",""],["tilt_deg","Tilt"," °"],
 ["battery_percent","Battery"," %"],["cargo_weight_kg","Cargo weight"," kg"]
];
const el = id => document.getElementById(id);
function node(tag, text, cls) {
 const n = document.createElement(tag); if (text !== undefined) n.textContent = text;
 if (cls) n.className = cls; return n;
}
function format(key, value, unit) {
 if (key === "door_open") return value ? "Open" : "Closed";
 if (key === "refrigeration_active") return value ? "On" : "Off";
 return (typeof value === "number" ? Number(value.toFixed(3)) : value) + unit;
}
async function update() {
 try {
  const r = await fetch("/api/status"); if (!r.ok) throw Error();
  const data = await r.json();
  el("connection").textContent = data.connected ? "MQTT connected" : "MQTT disconnected";
  el("connection").className = data.connected ? "ok" : "warn";
  el("updated").textContent = "Last reading: " + (data.last_update || "Unavailable") + " · Rejected: " + data.rejected;
  el("fleet").replaceChildren(); el("routes").replaceChildren();
  for (const id of ids) {
   const reading = data.devices[id], card = node("article", undefined, "card");
   card.append(node("h3", id));
   if (!reading) card.append(node("p", "Data unavailable", "muted"));
   else {
    card.append(node("p", reading.stale ? "Stale reading" : "Live reading", reading.stale ? "warn" : "ok"));
    const grid = node("div", undefined, "metrics");
    for (const [key,label,unit] of fields) {
     const item = node("div", undefined, "metric");
     item.append(node("span", label), node("b", format(key,reading[key],unit))); grid.append(item);
    }
    card.append(grid, node("p", "Current excursion: " + reading.excursion_seconds + " s · Run total: " + reading.total_excursion_seconds + " s"), node("p", reading.timestamp, "muted"));
    el("routes").append(node("p", id + " · " + reading.latitude + ", " + reading.longitude));
   }
   el("fleet").append(card);
  }
  if (!el("routes").children.length) el("routes").textContent = "No coordinates yet.";
  const ev = await fetch("/api/events"); if (!ev.ok) throw Error();
  const events = (await ev.json()).events;
  const table = node("table");
  for (const event of events) {
   const row = node("tr");
   for (const value of [event.timestamp,event.device_id,event.kind]) row.append(node("td",value));
   table.append(row);
  }
  el("events").replaceChildren(events.length ? table : node("p","No events yet.","muted"));
 } catch { el("connection").textContent = "Dashboard connection unavailable"; }
}
function charts() {
 const q = new URLSearchParams({device:el("device").value,hours:el("hours").value,t:Date.now()});
 el("temperature").src = "/plots/temperature_c.png?" + q;
 el("shock_g").src = "/plots/shock_g.png?" + q;
 el("route").src = "/plots/route.png?" + q;
}
el("device").addEventListener("change",charts); el("hours").addEventListener("change",charts);
update(); charts(); setInterval(update,2000); setInterval(charts,30000);
