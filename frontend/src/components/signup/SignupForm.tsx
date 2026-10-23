import { useRef, type ReactNode } from 'react';
import { View, type TextInputInstance } from 'react-native';

import Button from '@/components/ui/Button';
import TextField from '@/components/ui/TextField';
import { MIN_PASSWORD_LENGTH } from '@/utils/validation';

export type SignupValues = {
  full_name: string;
  email: string;
  phone: string;
  password: string;
  re_password: string;
};

export type SignupErrors = Partial<Record<keyof SignupValues, string>>;

type Props = {
  values: SignupValues;
  errors: SignupErrors;
  loading: boolean;
  /** Server error banner, shown right above the Create account button */
  banner?: ReactNode;
  onChange: (field: keyof SignupValues, value: string) => void;
  onSubmit: () => void;
};

export default function SignupForm({ values, errors, loading, banner, onChange, onSubmit }: Props) {
  const emailRef = useRef<TextInputInstance>(null);
  const phoneRef = useRef<TextInputInstance>(null);
  const passwordRef = useRef<TextInputInstance>(null);
  const confirmRef = useRef<TextInputInstance>(null);

  return (
    <View className="gap-4">
      <TextField
        label="Full name"
        value={values.full_name}
        error={errors.full_name}
        onChangeText={(text) => onChange('full_name', text)}
        placeholder="Your full name"
        autoCapitalize="words"
        autoComplete="name"
        textContentType="name"
        returnKeyType="next"
        onSubmitEditing={() => emailRef.current?.focus()}
      />
      <TextField
        ref={emailRef}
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
        onSubmitEditing={() => phoneRef.current?.focus()}
      />
      <TextField
        ref={phoneRef}
        label="Phone (optional)"
        value={values.phone}
        error={errors.phone}
        hint="Bangladeshi mobile number, e.g. 01712345678"
        onChangeText={(text) => onChange('phone', text.replace(/[^\d]/g, ''))}
        placeholder="01XXXXXXXXX"
        keyboardType="phone-pad"
        autoComplete="tel"
        textContentType="telephoneNumber"
        maxLength={11}
        returnKeyType="next"
        onSubmitEditing={() => passwordRef.current?.focus()}
      />
      <TextField
        ref={passwordRef}
        label="Password"
        value={values.password}
        error={errors.password}
        hint={`At least ${MIN_PASSWORD_LENGTH} characters`}
        onChangeText={(text) => onChange('password', text)}
        placeholder="Create a password"
        secureTextEntry
        autoComplete="new-password"
        textContentType="newPassword"
        returnKeyType="next"
        onSubmitEditing={() => confirmRef.current?.focus()}
      />
      <TextField
        ref={confirmRef}
        label="Confirm password"
        value={values.re_password}
        error={errors.re_password}
        onChangeText={(text) => onChange('re_password', text)}
        placeholder="Type the password again"
        secureTextEntry
        autoComplete="new-password"
        textContentType="newPassword"
        returnKeyType="go"
        onSubmitEditing={onSubmit}
      />
      {banner}
      <Button title="Create account" onPress={onSubmit} loading={loading} className="w-full" />
    </View>
  );
}
