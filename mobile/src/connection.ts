// Where the API is and the token, kept in the phone's secure storage (Android Keystore), not in files.
import * as SecureStore from "expo-secure-store";

import type { Connection } from "./api";

const KEY = "apodix.connection";

export async function loadConnection(): Promise<Connection | null> {
  const raw = await SecureStore.getItemAsync(KEY);
  return raw ? (JSON.parse(raw) as Connection) : null;
}

export async function saveConnection(c: Connection): Promise<void> {
  await SecureStore.setItemAsync(KEY, JSON.stringify(c));
}

export async function forgetConnection(): Promise<void> {
  await SecureStore.deleteItemAsync(KEY);
}
