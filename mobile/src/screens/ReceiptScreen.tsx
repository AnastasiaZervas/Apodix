import { useEffect, useState } from "react";
import { ActivityIndicator, Alert, Image, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";

import { api, type Connection, type Receipt } from "../api";
import { APPROVE_THRESHOLD, FIELDS, PAYMENT_LABELS, parse, show } from "../fields";
import { colors, ui } from "../theme";

type Props = { connection: Connection; receipt: Receipt; onBack: () => void; onChanged: (r: Receipt) => void };

export function ReceiptScreen({ connection, receipt, onBack, onChanged }: Props) {
  const [draft, setDraft] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  const [open, setOpen] = useState<string | null>(null); // the field whose reasons are shown

  useEffect(() => {
    setDraft(Object.fromEntries(FIELDS.map((f) => [f.key, show(f.kind, receipt.fields?.[f.key])])));
  }, [receipt]);

  const changed = FIELDS.filter((f) => draft[f.key] !== show(f.kind, receipt.fields?.[f.key]));

  async function save(approve: boolean) {
    setBusy(true);
    try {
      const fields = Object.fromEntries(changed.map((f) => [f.key, parse(f.kind, draft[f.key] ?? "")]));
      onChanged(await api.correct(connection, receipt.id, fields, approve));
    } catch (e) {
      Alert.alert("Δεν αποθηκεύτηκε", (e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  function remove() {
    Alert.alert("Διαγραφή απόδειξης;", "Σβήνεται και η φωτογραφία της.", [
      { text: "Άκυρο", style: "cancel" },
      { text: "Διαγραφή", style: "destructive", onPress: async () => {
        await api.remove(connection, receipt.id);
        onBack();
      } },
    ]);
  }

  const approved = receipt.status === "approved";
  return (
    <ScrollView style={{ backgroundColor: colors.bg }} contentContainerStyle={[ui.screen, { flex: 0 }]}>
      <Pressable onPress={onBack}><Text style={ui.link}>‹ Αποδείξεις</Text></Pressable>
      <View style={[styles.banner, { backgroundColor: approved ? "#e3f3ea" : "#fdf0e1" }]}>
        <Text style={{ color: approved ? colors.ok : colors.warn, fontWeight: "700" }}>
          {approved ? "Όλοι οι έλεγχοι πέρασαν" : `Θέλει έλεγχο: ${receipt.review_fields.map(label).join(", ")}`}
        </Text>
        {receipt.warnings.map((w) => <Text key={w} style={{ color: colors.bad }}>⚠ {w}</Text>)}
        {receipt.error && <Text style={{ color: colors.bad }}>{receipt.error}</Text>}
        {receipt.timings.total_s != null && (
          <Text style={styles.meta}>Διαβάστηκε σε {receipt.timings.total_s.toFixed(1)} s</Text>
        )}
      </View>

      <Image source={api.photo(connection, receipt.id)} style={styles.photo} resizeMode="contain" />

      {FIELDS.map((f) => {
        const conf = receipt.confidence[f.key];
        const sure = conf ? conf.score >= APPROVE_THRESHOLD : undefined;
        return (
          <View key={f.key} style={styles.field}>
            <Pressable style={styles.fieldHead} onPress={() => setOpen(open === f.key ? null : f.key)}>
              <Text style={ui.label}>{f.label}</Text>
              {conf && (
                <Text style={[styles.badge, { color: sure ? colors.ok : colors.warn }]}>
                  {sure ? "σίγουρο" : "έλεγξε"} {Math.round(conf.score * 100)}%
                </Text>
              )}
            </Pressable>
            {f.kind === "choice" ? (
              <View style={styles.choices}>
                {f.choices!.map((c) => (
                  <Pressable key={c} onPress={() => setDraft({ ...draft, [f.key]: c })}
                             style={[styles.choice, draft[f.key] === c && styles.choiceOn]}>
                    <Text style={{ color: draft[f.key] === c ? "#fff" : colors.ink }}>{PAYMENT_LABELS[c]}</Text>
                  </Pressable>
                ))}
              </View>
            ) : (
              <TextInput style={[ui.input, sure === false && { borderColor: colors.warn }]} value={draft[f.key]}
                         onChangeText={(t) => setDraft({ ...draft, [f.key]: t })}
                         keyboardType={f.kind === "money" ? "decimal-pad" : "default"}
                         placeholder={f.kind === "date" ? "ΕΕΕΕ-ΜΜ-ΗΗ" : f.kind === "time" ? "ΩΩ:ΛΛ" : ""} />
            )}
            {open === f.key && conf && conf.reasons.map((r) => <Text key={r} style={styles.meta}>· {r}</Text>)}
          </View>
        );
      })}

      <View style={styles.row}>
        <Pressable style={[ui.secondary, styles.grow]} onPress={() => save(false)} disabled={busy || !changed.length}>
          <Text style={[ui.secondaryText, styles.center]}>Αποθήκευση</Text>
        </Pressable>
        <Pressable style={[ui.primary, styles.grow]} onPress={() => save(true)} disabled={busy}>
          <Text style={[ui.primaryText, styles.center]}>{changed.length ? "Αποθήκευση και έγκριση" : "Έγκριση"}</Text>
        </Pressable>
      </View>
      {busy && <ActivityIndicator color={colors.accent} />}
      <Pressable onPress={remove}><Text style={[ui.link, { color: colors.bad }]}>Διαγραφή</Text></Pressable>
    </ScrollView>
  );
}

function label(key: string): string {
  return FIELDS.find((f) => f.key === key)?.label ?? key;
}

const styles = StyleSheet.create({
  banner: { borderRadius: 10, padding: 12, gap: 4 },
  photo: { width: "100%", height: 280, borderRadius: 10, backgroundColor: "#e8ecef" },
  field: { gap: 4 },
  fieldHead: { flexDirection: "row", justifyContent: "space-between", alignItems: "flex-end", minHeight: 32 },
  badge: { fontSize: 13, fontWeight: "600" },
  meta: { color: colors.muted, fontSize: 13 },
  choices: { flexDirection: "row", gap: 8 },
  choice: { borderColor: colors.line, borderWidth: 1, borderRadius: 8, paddingHorizontal: 14, paddingVertical: 10 },
  choiceOn: { backgroundColor: colors.accent, borderColor: colors.accent },
  row: { flexDirection: "row", gap: 12, marginTop: 16 },
  grow: { flex: 1 },
  center: { textAlign: "center" },
});
