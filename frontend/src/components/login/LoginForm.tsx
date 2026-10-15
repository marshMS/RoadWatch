import { useRef } from 'react';
import { View, type TextInput } from 'react-native';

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
  onChange: (field: keyof LoginValues, value: string) => void;
  onSubmit: () => void;
  onForgotPassword: () => void;
};

export default function LoginForm({ values, errors, loading, onChange, onSubmit, onForgotPassword }: Props) {
  const passwordRef = useRef<TextInput>(null);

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
      <View className="-mt-2 items-end">
        <Button variant="link" title="Forgot password?" onPress={onForgotPassword} />
      </View>
      <Button title="Log in" onPress={onSubmit} loading={loading} />
    </View>
  );
}
