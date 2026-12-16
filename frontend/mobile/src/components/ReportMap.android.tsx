import React, { useState } from 'react';
import { Image, Linking, Pressable, StyleSheet, Text, View } from 'react-native';
import { Button } from './ui';

type Point = { lat: number; lng: number };

// Android builds without a Google Maps key can still display an optional pin picker.
export default function ReportMap({ coords, onChange }: { coords: Point | null; onChange: (p: Point) => void }) {
  const [open, setOpen] = useState(false);
  const [zoom, setZoom] = useState(15);
  const [width, setWidth] = useState(0);
  const [failed, setFailed] = useState(false);
  if (!coords) return null;
  if (!open || failed) return <Button kind="soft" title={failed ? 'Map unavailable · retry' : 'Adjust pin on map'}
    onPress={() => { setOpen(true); setFailed(false); }} />;
  const size = 256 * 2 ** zoom;
  const radians = Math.max(-85.0511, Math.min(85.0511, coords.lat)) * Math.PI / 180;
  const left = size * (coords.lng / 360 + 0.5) - width / 2;
  const top = size * (1 - Math.asinh(Math.tan(radians)) / Math.PI) / 2 - 95;
  const tiles = [];
  for (let x = Math.floor(left / 256); x * 256 < left + width; x++) {
    for (let y = Math.floor(top / 256); y * 256 < top + 190; y++) {
      if (y < 0 || y >= 2 ** zoom) continue;
      const col = (x + 2 ** zoom) % 2 ** zoom;
      const uri = `https://tile.openstreetmap.org/${zoom}/${col}/${y}.png`;
      tiles.push(<Image key={uri} source={{ uri, headers: { 'User-Agent': 'CivicSetu/0.1.2 (com.civicsetu.mobile)' } }}
        onError={() => setFailed(true)} style={{ position: 'absolute', width: 256, height: 256, left: x * 256 - left, top: y * 256 - top }} />);
    }
  }
  return <View>
    <Pressable accessibilityLabel="Tap to move pin" style={s.map} onLayout={e => setWidth(e.nativeEvent.layout.width)}
      onPress={({ nativeEvent: e }) => {
        const lng = ((left + e.locationX) / size * 360 + 360) % 360 - 180;
        const lat = Math.atan(Math.sinh(Math.PI * (1 - 2 * (top + e.locationY) / size))) * 180 / Math.PI;
        onChange({ lat, lng });
      }}>
      <View pointerEvents="none" style={StyleSheet.absoluteFill}>{tiles}</View>
      <View pointerEvents="none" style={s.pin} />
    </Pressable>
    <View style={s.controls}>
      <Text onPress={() => setZoom(Math.max(3, zoom - 1))} style={s.zoom}>−</Text>
      <Text onPress={() => void Linking.openURL('https://www.openstreetmap.org/copyright').catch(() => {})}>© OpenStreetMap contributors</Text>
      <Text onPress={() => setZoom(Math.min(19, zoom + 1))} style={s.zoom}>+</Text>
    </View>
  </View>;
}

const s = StyleSheet.create({
  map: { height: 190, overflow: 'hidden', backgroundColor: '#eee', alignItems: 'center', justifyContent: 'center' },
  pin: { width: 16, height: 16, borderRadius: 8, backgroundColor: '#89172e', borderColor: 'white', borderWidth: 2 },
  controls: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap' },
  zoom: { padding: 8, fontSize: 22 },
});
