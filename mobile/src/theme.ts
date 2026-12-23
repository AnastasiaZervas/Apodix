import { StyleSheet } from "react-native";

export const colors = {
  bg: "#f4f6f8",
  card: "#ffffff",
  ink: "#14202b",
  muted: "#5b6b7a",
  accent: "#1f5fbf",
  ok: "#1d7a46",
  warn: "#b25e00",
  bad: "#b3261e",
  line: "#d9e0e6",
};

export const ui = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.bg, padding: 16, gap: 8 },
  title: { fontSize: 22, fontWeight: "700", color: colors.ink, marginBottom: 8 },
  label: { fontSize: 14, color: colors.muted, marginTop: 8 },
  input: {
    backgroundColor: colors.card, borderColor: colors.line, borderWidth: 1, borderRadius: 8,
    paddingHorizontal: 12, paddingVertical: 10, fontSize: 16, color: colors.ink,
  },
  primary: { backgroundColor: colors.accent, borderRadius: 8, paddingHorizontal: 18, paddingVertical: 12, minHeight: 44 },
  primaryText: { color: "#fff", fontSize: 16, fontWeight: "600" },
  secondary: { borderColor: colors.accent, borderWidth: 1, borderRadius: 8, paddingHorizontal: 18, paddingVertical: 12, minHeight: 44 },
  secondaryText: { color: colors.accent, fontSize: 16, fontWeight: "600" },
  link: { color: colors.accent, fontSize: 16, paddingVertical: 12 },
  card: { backgroundColor: colors.card, borderRadius: 10, padding: 12, borderColor: colors.line, borderWidth: 1 },
});
