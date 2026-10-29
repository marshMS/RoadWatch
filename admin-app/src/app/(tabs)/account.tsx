import { useState } from 'react';
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text } from 'react-native';

import { Card, CardTitle } from '@/components/card';
import { API_URL } from '@/lib/config';
import { useSession } from '@/lib/session';
import { colors, radius, space } from '@/theme';

export default function Account() {
  const { username, signOut } = useSession();
  const [busy, setBusy] = useState(false);

  const onSignOut = async () => {
    setBusy(true);
    await signOut();
  };

  return (
    <ScrollView style={styles.screen} contentContainerStyle={styles.content}>
      <Card>
        <CardTitle>Signed in</CardTitle>
        <Text style={styles.label}>Administrator</Text>
        <Text style={styles.value}>{username}</Text>
        <Text style={[styles.label, styles.gap]}>Server</Text>
        <Text style={styles.value}>{API_URL}</Text>
      </Card>

      <Pressable accessibilityRole="button" disabled={busy} onPress={onSignOut} style={styles.button}>
        {busy ? <ActivityIndicator color={colors.bad} /> : <Text style={styles.buttonText}>Sign out</Text>}
      </Pressable>
      <Text style={styles.hint}>Signing out also ends this phone&apos;s login on the server.</Text>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.background },
  content: { padding: space.lg, gap: space.lg },
  label: { color: colors.quiet, fontSize: 12 },
  gap: { marginTop: space.md },
  value: { color: colors.loud, fontSize: 15 },
  button: {
    alignItems: 'center',
    backgroundColor: colors.card,
    borderColor: colors.bad,
    borderWidth: 1,
    borderRadius: radius.control,
    paddingVertical: space.md,
  },
  buttonText: { color: colors.bad, fontSize: 16, fontWeight: '600' },
  hint: { color: colors.quiet, fontSize: 12, textAlign: 'center' },
});
