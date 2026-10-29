import { StyleSheet, Text, View, type ViewProps } from 'react-native';

import { colors, radius, space } from '@/theme';

export function Card({ style, ...props }: ViewProps) {
  return <View style={[styles.card, style]} {...props} />;
}

export function CardTitle({ children }: { children: string }) {
  return <Text style={styles.title}>{children}</Text>;
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: radius.card,
    padding: space.lg,
  },
  title: {
    color: colors.loud,
    fontSize: 15,
    fontWeight: '600',
    marginBottom: space.md,
  },
});
