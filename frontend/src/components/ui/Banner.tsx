import Ionicons from '@expo/vector-icons/Ionicons';
import type { ComponentProps, ReactNode } from 'react';
import { Text, View } from 'react-native';

import { colors } from '@/theme/colors';

type Variant = 'info' | 'success' | 'warning' | 'error' | 'offline' | 'ai';
type IconName = ComponentProps<typeof Ionicons>['name'];

type Props = {
  variant: Variant;
  /** One sentence: what happened / what to do */
  message: string;
  /** Optional action under the message, e.g. a small "Resend" button */
  children?: ReactNode;
};

const boxStyles: Record<Variant, string> = {
  info: 'bg-action-tint',
  success: 'bg-success-tint',
  warning: 'bg-warning-tint',
  error: 'bg-danger-tint',
  offline: 'bg-offline',
  ai: 'bg-card border border-dashed border-action',
};

const textStyles: Record<Variant, string> = {
  info: 'text-navy',
  success: 'text-success-ink',
  warning: 'text-warning-ink',
  error: 'text-danger-ink',
  offline: 'text-white',
  ai: 'text-navy',
};

const icons: Record<Variant, { name: IconName; color: string }> = {
  info: { name: 'information-circle', color: colors.navy },
  success: { name: 'checkmark-circle', color: colors.successInk },
  warning: { name: 'warning', color: colors.warningInk },
  error: { name: 'alert-circle', color: colors.dangerInk },
  offline: { name: 'cloud-offline', color: colors.white },
  ai: { name: 'sparkles', color: colors.action },
};

/** Inline message with an icon — CLAUDE.md §4.4 */
export default function Banner({ variant, message, children }: Props) {
  const icon = icons[variant];

  return (
    <View
      accessibilityRole={variant === 'error' ? 'alert' : undefined}
      accessibilityLiveRegion="polite"
      className={`flex-row gap-2 rounded-field p-3 ${boxStyles[variant]}`}>
      <Ionicons name={icon.name} size={20} color={icon.color} />
      <View className="flex-1 gap-2">
        <Text className={`text-small ${textStyles[variant]}`}>{message}</Text>
        {children}
      </View>
    </View>
  );
}
