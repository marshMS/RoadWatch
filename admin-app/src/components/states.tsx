import { ActivityIndicator, Pressable, StyleSheet, Text, View } from 'react-native';

import { colors, radius, space } from '@/theme';

export function Loading() {
  return (
    <View style={styles.center}>
      <ActivityIndicator color={colors.blue} size="large" />
    </View>
  );
}

export function ErrorMessage({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <View style={styles.center}>
      <Text style={styles.message}>{message}</Text>
      <Pressable accessibilityRole="button" onPress={onRetry} style={styles.button}>
        <Text style={styles.buttonText}>Try again</Text>
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  center: { flex: 1, alignItems: 'center', justifyContent: 'center', padding: space.xl, gap: space.lg },
  message: { color: colors.text, fontSize: 15, textAlign: 'center', lineHeight: 22 },
  button: {
    backgroundColor: colors.blue,
    borderRadius: radius.control,
    paddingHorizontal: space.xl,
    paddingVertical: space.md,
  },
  buttonText: { color: colors.white, fontWeight: '600', fontSize: 15 },
});
