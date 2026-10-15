import { useRouter } from 'expo-router';
import { useState } from 'react';

import { parseApiError } from '@/api/errors';
import LoginForm, { type LoginErrors, type LoginValues } from '@/components/login/LoginForm';
import AuthLayout from '@/components/ui/AuthLayout';
import AuthSwitchLink from '@/components/ui/AuthSwitchLink';
import Banner from '@/components/ui/Banner';
import { useAuth } from '@/context/AuthContext';
import { compactErrors, validateEmail } from '@/utils/validation';

const LOGIN_FAILED_MESSAGE = 'Email or password is incorrect. Check them and try again.';

export default function LoginScreen() {
  const router = useRouter();
  const { login } = useAuth();

  const [values, setValues] = useState<LoginValues>({ email: '', password: '' });
  const [errors, setErrors] = useState<LoginErrors>({});
  const [formError, setFormError] = useState<string>();
  const [loading, setLoading] = useState(false);

  const handleChange = (field: keyof LoginValues, value: string) => {
    setValues((prev) => ({ ...prev, [field]: value }));
    setErrors((prev) => ({ ...prev, [field]: undefined }));
  };

  const handleSubmit = async () => {
    const nextErrors = compactErrors<keyof LoginValues>({
      email: validateEmail(values.email),
      password: values.password ? undefined : 'Password is required.',
    });
    setErrors(nextErrors);
    setFormError(undefined);
    if (Object.keys(nextErrors).length > 0) return;

    setLoading(true);
    try {
      // On success the protected navigator switches to Home by itself
      await login(values.email, values.password);
    } catch (error) {
      const apiError = parseApiError(error);
      if (apiError.status === 401) {
        setFormError(LOGIN_FAILED_MESSAGE);
      } else {
        setErrors({ email: apiError.fieldErrors.email, password: apiError.fieldErrors.password });
        setFormError(apiError.message);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthLayout
      title="Welcome back"
      subtitle="Log in to report and track road issues."
      footer={
        <AuthSwitchLink
          prompt="Don't have an account?"
          actionLabel="Create account"
          onPress={() => router.push('/signup')}
        />
      }>
      <LoginForm
        values={values}
        errors={errors}
        loading={loading}
        banner={formError ? <Banner variant="error" message={formError} /> : null}
        onChange={handleChange}
        onSubmit={handleSubmit}
        onForgotPassword={() => router.push('/forgot-password')}
      />
    </AuthLayout>
  );
}
