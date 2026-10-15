import { ActivityIndicator, Pressable, Text } from 'react-native';

type Variant = 'primary' | 'secondary' | 'link';

type Props = {
  title: string;
  onPress: () => void;
  variant?: Variant;
  loading?: boolean;
  disabled?: boolean;
  className?: string;
};

const containerStyles: Record<Variant, string> = {
  primary: 'min-h-12 rounded-xl bg-brand-blue px-5',
  secondary: 'min-h-12 rounded-xl border border-brand-border bg-white px-5',
  link: 'min-h-11 px-2',
};

const textStyles: Record<Variant, string> = {
  primary: 'text-base font-semibold text-white',
  secondary: 'text-base font-semibold text-brand-navy',
  link: 'text-sm font-semibold text-brand-blue',
};

export default function Button({
  title,
  onPress,
  variant = 'primary',
  loading = false,
  disabled = false,
  className = '',
}: Props) {
  const isDisabled = disabled || loading;

  return (
    <Pressable
      accessibilityRole="button"
      accessibilityState={{ disabled: isDisabled, busy: loading }}
      disabled={isDisabled}
      onPress={onPress}
      className={`flex-row items-center justify-center active:opacity-80 ${containerStyles[variant]} ${
        isDisabled ? 'opacity-60' : ''
      } ${className}`}>
      {loading ? (
        <ActivityIndicator color={variant === 'primary' ? '#FFFFFF' : '#166BDB'} />
      ) : (
        <Text className={textStyles[variant]}>{title}</Text>
      )}
    </Pressable>
  );
}
