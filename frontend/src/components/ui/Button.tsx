import { ActivityIndicator, Pressable, Text, View } from 'react-native';

import { colors } from '@/theme/colors';

type Variant = 'primary' | 'secondary' | 'danger' | 'ghost';
type Size = 'default' | 'small';

type Props = {
  title: string;
  onPress: () => void;
  variant?: Variant;
  /** 'small' is only for actions inside cards, never the main action */
  size?: Size;
  loading?: boolean;
  disabled?: boolean;
  accessibilityLabel?: string;
  className?: string;
};

const base = 'flex-row items-center justify-center gap-2 rounded-btn';

const sizes: Record<Size, { box: string; text: string }> = {
  default: { box: 'min-h-11 px-4', text: 'text-body' },
  small: { box: 'min-h-9 px-3', text: 'text-small' },
};

const variants: Record<Variant, string> = {
  primary: 'bg-action active:bg-action-pressed',
  secondary: 'bg-card border-[1.5px] border-field active:bg-action-tint',
  danger: 'bg-danger active:opacity-90',
  ghost: 'bg-transparent active:bg-action-tint',
};

const textColors: Record<Variant, string> = {
  primary: 'text-white',
  secondary: 'text-navy',
  danger: 'text-white',
  ghost: 'text-action',
};

const spinnerColors: Record<Variant, string> = {
  primary: colors.white,
  secondary: colors.action,
  danger: colors.white,
  ghost: colors.action,
};

export default function Button({
  title,
  onPress,
  variant = 'primary',
  size = 'default',
  loading = false,
  disabled = false,
  accessibilityLabel,
  className = '',
}: Props) {
  // Loading keeps the variant's colours; only a real disabled state greys it out
  const showDisabled = disabled && !loading;
  const boxColor = showDisabled ? 'bg-disabled-bg border-disabled-bg' : variants[variant];
  const textColor = showDisabled ? 'text-disabled' : textColors[variant];

  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={accessibilityLabel ?? title}
      accessibilityState={{ disabled: disabled || loading, busy: loading }}
      disabled={disabled || loading}
      onPress={onPress}
      className={`${base} ${sizes[size].box} ${boxColor} ${className}`}>
      {/* The label stays in place (invisible) while loading so the button keeps its width */}
      <Text className={`${sizes[size].text} font-bold ${textColor} ${loading ? 'opacity-0' : ''}`}>{title}</Text>
      {loading ? (
        <View className="absolute inset-0 items-center justify-center">
          <ActivityIndicator color={spinnerColors[variant]} />
        </View>
      ) : null}
    </Pressable>
  );
}
