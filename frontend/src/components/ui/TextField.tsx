import { useState, type Ref } from 'react';
import { Text, TextInput, View, type TextInputProps } from 'react-native';

type Props = Omit<TextInputProps, 'className'> & {
  label: string;
  error?: string;
  hint?: string;
  ref?: Ref<TextInput>;
};

export default function TextField({ label, error, hint, ref, onFocus, onBlur, ...inputProps }: Props) {
  const [isFocused, setIsFocused] = useState(false);

  const borderClass = error ? 'border-red-500' : isFocused ? 'border-brand-blue' : 'border-brand-border';

  return (
    <View className="gap-1.5">
      <Text className="text-sm font-medium text-brand-navy">{label}</Text>
      <TextInput
        ref={ref}
        accessibilityLabel={label}
        placeholderTextColor="#94A3B8"
        onFocus={(event) => {
          setIsFocused(true);
          onFocus?.(event);
        }}
        onBlur={(event) => {
          setIsFocused(false);
          onBlur?.(event);
        }}
        className={`min-h-12 rounded-xl border bg-white px-4 text-base text-slate-900 ${borderClass}`}
        {...inputProps}
      />
      {error ? (
        <Text className="text-xs text-red-600">{error}</Text>
      ) : hint ? (
        <Text className="text-xs text-slate-500">{hint}</Text>
      ) : null}
    </View>
  );
}
