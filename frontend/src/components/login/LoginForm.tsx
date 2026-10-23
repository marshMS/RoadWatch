import { useRef, type ReactNode } from 'react';
import { View, type TextInputInstance } from 'react-native';

import Button from '@/components/ui/Button';
import TextField from '@/components/ui/TextField';

export type LoginValues = {
  email: string;
  password: string;
};

export type LoginErrors = Partial<Record<keyof LoginValues, string>>;

type Props = {
  values: LoginValues;
  errors: LoginErrors;
  loading: boolean;
  /** Server error banner, shown right above the Log in button */
  banner?: ReactNode;
  onChange: (field: keyof LoginValues, value: string) => void;
  onSubmit: () => void;
  onForgotPassword: () => void;
};

export default function LoginForm({
  values,
  errors,
  loading,
  banner,
  onChange,
  onSubmit,
  onForgotPassword,
}: Props) {
  const passwordRef = useRef<TextInputInstance>(null);

  return (
    <View className="gap-4">
      <TextField
        label="Email"
        value={values.email}
        error={errors.email}
        onChangeText={(text) => onChange('email', text)}
        placeholder="you@example.com"
        autoCapitalize="none"
        autoComplete="email"
        keyboardType="email-address"
        textContentType="emailAddress"
        returnKeyType="next"
        onSubmitEditing={() => passwordRef.current?.focus()}
      />
      <View className="gap-1">
        <TextField
          ref={passwordRef}
          label="Password"
          value={values.password}
          error={errors.password}
          onChangeText={(text) => onChange('password', text)}
          placeholder="Your password"
          secureTextEntry
          autoComplete="password"
          textContentType="password"
          returnKeyType="go"
          onSubmitEditing={onSubmit}
        />
        <Button variant="ghost" title="Forgot password?" onPress={onForgotPassword} className="self-end" />
      </View>
      {banner}
      <Button title="Log in" onPress={onSubmit} loading={loading} className="w-full" />
    </View>
  );
}
