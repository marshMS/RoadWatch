import { useState, type Ref } from 'react';
import { Text, TextInput, View, type TextInputInstance, type TextInputProps } from 'react-native';

import { colors } from '@/theme/colors';

type Props = Omit<TextInputProps, 'className'> & {
  label: string;
  error?: string;
  /** Helper text shown under the input when there is no error */
  hint?: string;
  ref?: Ref<TextInputInstance>;
};

/** Label above, error (or hint) below — CLAUDE.md §4.4 */
export default function TextField({ label, error, hint, ref, onFocus, onBlur, ...inputProps }: Props) {
  const [focused, setFocused] = useState(false);

  const borderColor = error ? 'border-danger' : focused ? 'border-action' : 'border-field';

  return (
    <View className="gap-1">
      <Text className="text-small font-bold text-ink">{label}</Text>
      <TextInput
        ref={ref}
        accessibilityLabel={label}
        placeholderTextColor={colors.disabled}
        onFocus={(event) => {
          setFocused(true);
          onFocus?.(event);
        }}
        onBlur={(event) => {
          setFocused(false);
          onBlur?.(event);
        }}
        className={`min-h-12 rounded-field border-[1.5px] bg-card px-3 text-body text-ink ${borderColor}`}
        {...inputProps}
      />
      {error ? (
        <Text accessibilityLiveRegion="polite" className="text-caption text-danger-ink">
          {error}
        </Text>
      ) : hint ? (
        <Text className="text-caption text-muted">{hint}</Text>
      ) : null}
    </View>
  );
}
