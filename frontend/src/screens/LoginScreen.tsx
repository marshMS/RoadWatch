import { useRouter } from 'expo-router';
import { useState } from 'react';

import { parseApiError } from '@/api/errors';
import ActivationNotice from '@/components/login/ActivationNotice';
import LoginForm, { type LoginErrors, type LoginValues } from '@/components/login/LoginForm';
import AuthLayout from '@/components/ui/AuthLayout';
import AuthSwitchLink from '@/components/ui/AuthSwitchLink';
import FormError from '@/components/ui/FormError';
import { useAuth } from '@/context/AuthContext';
import { compactErrors, validateEmail } from '@/utils/validation';

export default function LoginScreen() {
  const router = useRouter();
  const { login, resendActivation } = useAuth();

  const [values, setValues] = useState<LoginValues>({ email: '', password: '' });
  const [errors, setErrors] = useState<LoginErrors>({});
  const [formError, setFormError] = useState<string>();
  const [showActivationNotice, setShowActivationNotice] = useState(false);
  const [loading, setLoading] = useState(false);
  const [resending, setResending] = useState(false);
  const [resendResult, setResendResult] = useState<string>();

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
    setShowActivationNotice(false);
    setResendResult(undefined);
    if (Object.keys(nextErrors).length > 0) return;

    setLoading(true);
    try {
      // On success the protected navigator switches to Home by itself
      await login(values.email, values.password);
    } catch (error) {
      const apiError = parseApiError(error);
      if (apiError.status === 401) {
        setShowActivationNotice(true);
      } else {
        setErrors({ email: apiError.fieldErrors.email, password: apiError.fieldErrors.password });
        setFormError(apiError.message);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleResend = async () => {
    const emailError = validateEmail(values.email);
    if (emailError) {
      setErrors((prev) => ({ ...prev, email: emailError }));
      return;
    }

    setResending(true);
    try {
      await resendActivation(values.email);
      setResendResult('If your account still needs activating, a new email is on its way.');
    } catch (error) {
      setResendResult(parseApiError(error).message);
    } finally {
      setResending(false);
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
      {showActivationNotice ? (
        <ActivationNotice onResend={handleResend} resending={resending} resendResult={resendResult} />
      ) : (
        <FormError message={formError} />
      )}
      <LoginForm
        values={values}
        errors={errors}
        loading={loading}
        onChange={handleChange}
        onSubmit={handleSubmit}
        onForgotPassword={() => router.push('/forgot-password')}
      />
    </AuthLayout>
  );
}
