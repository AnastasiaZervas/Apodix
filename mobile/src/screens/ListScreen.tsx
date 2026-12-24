import { useCallback, useEffect, useState } from "react";
import { ActivityIndicator, FlatList, Pressable, RefreshControl, StyleSheet, Text, View } from "react-native";

import { api, type Connection, type ReceiptSummary } from "../api";
import { show } from "../fields";
import { colors, ui } from "../theme";

type Props = {
  connection: Connection;
  onOpen: (id: string) => void;
  onCamera: () => void;
  onGallery: () => void;
  onSettings: () => void;
};

export function ListScreen({ connection, onOpen, onCamera, onGallery, onSettings }: Props) {
  const [items, setItems] = useState<ReceiptSummary[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  // Only a pull drives the RefreshControl: on Android it can stay stuck spinning when `refreshing` turns
  // true and false again before it is laid out, as a fast first load (or a fast error) does.
  const [pulling, setPulling] = useState(false);

  const load = useCallback(async () => {
    try {
      setItems(await api.list(connection));
      setError(null);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }, [connection]);

  const pull = useCallback(async () => {
    setPulling(true);
    await load();
    setPulling(false);
  }, [load]);

  useEffect(() => {
    setLoading(true);
    load();
  }, [load]);

  return (
    <View style={ui.screen}>
      <View style={styles.header}>
        <Text style={ui.title}>Αποδείξεις</Text>
        <Pressable onPress={onSettings}><Text style={ui.link}>Ρυθμίσεις</Text></Pressable>
      </View>
      <View style={styles.actions}>
        <Pressable style={[ui.primary, styles.grow]} onPress={onCamera}>
          <Text style={[ui.primaryText, styles.center]}>Φωτογραφία</Text>
        </Pressable>
        <Pressable style={[ui.secondary, styles.grow]} onPress={onGallery}>
          <Text style={[ui.secondaryText, styles.center]}>Από τη συλλογή</Text>
        </Pressable>
      </View>
      {loading && <ActivityIndicator color={colors.accent} style={styles.loading} />}
      {error && <Text style={{ color: colors.bad }}>Δεν φορτώθηκαν: {error}</Text>}
      <FlatList
        data={items}
        keyExtractor={(r) => r.id}
        refreshControl={<RefreshControl refreshing={pulling} onRefresh={pull} />}
        ListEmptyComponent={!loading && !error ? <Text style={styles.empty}>Καμία απόδειξη ακόμα.</Text> : undefined}
        renderItem={({ item }) => (
          <Pressable style={[ui.card, styles.item]} onPress={() => onOpen(item.id)}>
            <View style={styles.grow}>
              <Text style={styles.merchant}>{item.merchant_name ?? "—"}</Text>
              <Text style={styles.meta}>{item.issue_date ?? new Date(item.created_at).toLocaleDateString("el-GR")}</Text>
            </View>
            <View style={styles.right}>
              <Text style={styles.total}>{item.total != null ? `${show("money", item.total)} €` : "—"}</Text>
              <Text style={{ color: item.status === "approved" ? colors.ok : colors.warn }}>
                {item.status === "approved" ? "Ελέγχθηκε" : "Θέλει έλεγχο"}
              </Text>
            </View>
          </Pressable>
        )}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  header: { flexDirection: "row", justifyContent: "space-between", alignItems: "center" },
  actions: { flexDirection: "row", gap: 12, marginBottom: 12 },
  grow: { flex: 1 },
  center: { textAlign: "center" },
  item: { flexDirection: "row", marginBottom: 8, alignItems: "center" },
  merchant: { fontSize: 16, fontWeight: "600", color: colors.ink },
  meta: { color: colors.muted, marginTop: 2 },
  right: { alignItems: "flex-end" },
  total: { fontSize: 16, fontWeight: "700", color: colors.ink },
  empty: { color: colors.muted, textAlign: "center", marginTop: 32 },
  loading: { marginVertical: 16 },
});
