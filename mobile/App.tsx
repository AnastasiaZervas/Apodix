// Apodix: photograph a receipt, see what was read and how sure the checks are, fix, keep.
import * as ImagePicker from "expo-image-picker";
import { StatusBar } from "expo-status-bar";
import { useEffect, useState } from "react";
import { ActivityIndicator, Alert, Text, View } from "react-native";
import { SafeAreaProvider, SafeAreaView } from "react-native-safe-area-context";

import { api, type Connection, type Receipt } from "./src/api";
import { loadConnection, saveConnection } from "./src/connection";
import { preparePhoto } from "./src/photo";
import { ListScreen } from "./src/screens/ListScreen";
import { ReceiptScreen } from "./src/screens/ReceiptScreen";
import { SettingsScreen } from "./src/screens/SettingsScreen";
import { colors, ui } from "./src/theme";

type View_ = { name: "list" } | { name: "receipt"; receipt: Receipt } | { name: "settings" };

export default function App() {
  const [connection, setConnection] = useState<Connection | null | undefined>(undefined);
  const [view, setView] = useState<View_>({ name: "list" });
  const [reading, setReading] = useState(false);

  useEffect(() => {
    // A store that cannot be read is treated as "not set up yet", not left as an endless spinner.
    loadConnection().then(setConnection, () => setConnection(null));
  }, []);

  async function capture(source: "camera" | "gallery") {
    if (!connection) return;
    const permission = source === "camera"
      ? await ImagePicker.requestCameraPermissionsAsync()
      : await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (!permission.granted) {
      Alert.alert("Χωρίς άδεια", source === "camera" ? "Η εφαρμογή χρειάζεται την κάμερα." : "Η εφαρμογή χρειάζεται τις φωτογραφίες.");
      return;
    }
    const options: ImagePicker.ImagePickerOptions = { mediaTypes: ["images"], quality: 1, exif: false };
    const picked = source === "camera"
      ? await ImagePicker.launchCameraAsync(options)
      : await ImagePicker.launchImageLibraryAsync(options);
    if (picked.canceled || !picked.assets.length) return;
    setReading(true);
    try {
      const photo = await preparePhoto(picked.assets[0]); // shrunk on the phone, see src/photo.ts
      setView({ name: "receipt", receipt: await api.upload(connection, photo) });
    } catch (e) {
      Alert.alert("Δεν διαβάστηκε", (e as Error).message);
    } finally {
      setReading(false);
    }
  }

  async function open(id: string) {
    if (!connection) return;
    try {
      setView({ name: "receipt", receipt: await api.get(connection, id) });
    } catch (e) {
      Alert.alert("Δεν άνοιξε", (e as Error).message);
    }
  }

  let body;
  if (connection === undefined) {
    body = <ActivityIndicator style={{ marginTop: 64 }} color={colors.accent} />;
  } else if (connection === null || view.name === "settings") {
    body = (
      <SettingsScreen initial={connection} onCancel={connection ? () => setView({ name: "list" }) : undefined}
                      onSaved={async (c) => {
                        await saveConnection(c);
                        setConnection(c);
                        setView({ name: "list" });
                      }} />
    );
  } else if (view.name === "receipt") {
    body = <ReceiptScreen connection={connection} receipt={view.receipt} onBack={() => setView({ name: "list" })}
                          onChanged={(r) => setView({ name: "receipt", receipt: r })} />;
  } else {
    body = <ListScreen connection={connection} onOpen={open} onCamera={() => capture("camera")}
                       onGallery={() => capture("gallery")} onSettings={() => setView({ name: "settings" })} />;
  }

  return (
    <SafeAreaProvider>
      <SafeAreaView style={{ flex: 1, backgroundColor: colors.bg }}>
        <StatusBar style="dark" />
        {body}
        {reading && (
          <View style={[ui.card, { position: "absolute", left: 24, right: 24, bottom: 48, alignItems: "center", gap: 8 }]}>
            <ActivityIndicator color={colors.accent} />
            <Text style={{ color: colors.ink }}>Διαβάζεται η απόδειξη…</Text>
          </View>
        )}
      </SafeAreaView>
    </SafeAreaProvider>
  );
}
