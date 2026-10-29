import { useState } from 'react';
import {
  ActivityIndicator,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from 'react-native';

import { API_URL } from '@/lib/config';
import { useSession } from '@/lib/session';
import { colors, radius, space } from '@/theme';

export default function SignIn() {
  const { signIn } = useSession();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const canSubmit = username.trim().length > 0 && password.length > 0 && !busy;

  const submit = async () => {
    setBusy(true);
    setError(null);
    try {
      await signIn(username.trim(), password);
      // The navigator moves to the app by itself once the session exists
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Could not sign in.');
      setBusy(false);
    }
  };

  return (
    <KeyboardAvoidingView style={styles.screen} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
      <ScrollView contentContainerStyle={styles.content} keyboardShouldPersistTaps="handled">
        <Text style={styles.brand}>RoadWatch Dhaka</Text>
        <Text style={styles.subtitle}>Administrator sign in</Text>

        <View style={styles.field}>
          <Text style={styles.label}>Username</Text>
          <TextInput
            value={username}
            onChangeText={setUsername}
            autoCapitalize="none"
            autoCorrect={false}
            textContentType="username"
            returnKeyType="next"
            style={styles.input}
          />
        </View>

        <View style={styles.field}>
          <Text style={styles.label}>Password</Text>
          <TextInput
            value={password}
            onChangeText={setPassword}
            secureTextEntry
            autoCapitalize="none"
            textContentType="password"
            returnKeyType="go"
            onSubmitEditing={canSubmit ? submit : undefined}
            style={styles.input}
          />
        </View>

        {error && (
          <Text accessibilityRole="alert" style={styles.error}>
            {error}
          </Text>
        )}

        <Pressable
          accessibilityRole="button"
          disabled={!canSubmit}
          onPress={submit}
          style={[styles.button, !canSubmit && styles.buttonDisabled]}>
          {busy ? <ActivityIndicator color={colors.white} /> : <Text style={styles.buttonText}>Sign in</Text>}
        </Pressable>

        <Text style={styles.server}>Server: {API_URL}</Text>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.navy },
  content: { flexGrow: 1, justifyContent: 'center', padding: space.xl, gap: space.lg },
  brand: { color: colors.white, fontSize: 30, fontWeight: '700' },
  subtitle: { color: colors.blueSoft, fontSize: 16, marginBottom: space.md },
  field: { gap: 6 },
  label: { color: colors.blueSoft, fontSize: 13, fontWeight: '600' },
  input: {
    backgroundColor: colors.white,
    borderRadius: radius.control,
    color: colors.loud,
    fontSize: 16,
    paddingHorizontal: space.md,
    paddingVertical: 12,
  },
  error: {
    backgroundColor: '#fdecea',
    borderRadius: radius.control,
    color: colors.bad,
    fontSize: 14,
    padding: space.md,
  },
  button: {
    alignItems: 'center',
    backgroundColor: colors.blue,
    borderRadius: radius.control,
    paddingVertical: 14,
  },
  buttonDisabled: { opacity: 0.5 },
  buttonText: { color: colors.white, fontSize: 16, fontWeight: '600' },
  server: { color: colors.blueSoft, fontSize: 12, textAlign: 'center', opacity: 0.8 },
});
