import { useRouter } from 'expo-router';
import { useState } from 'react';

import { REQUIRE_ACTIVATION } from '@/api/config';
import { parseApiError } from '@/api/errors';
import SignupForm, { type SignupErrors, type SignupValues } from '@/components/signup/SignupForm';
import SignupSuccess from '@/components/signup/SignupSuccess';
import AuthLayout from '@/components/ui/AuthLayout';
import AuthSwitchLink from '@/components/ui/AuthSwitchLink';
import FormError from '@/components/ui/FormError';
import { useAuth } from '@/context/AuthContext';
import { compactErrors, validateBdPhone, validateEmail, validatePassword } from '@/utils/validation';

const EMPTY_VALUES: SignupValues = { full_name: '', email: '', phone: '', password: '', re_password: '' };
const FIELDS = Object.keys(EMPTY_VALUES) as (keyof SignupValues)[];

function validate(values: SignupValues): SignupErrors {
  return compactErrors<keyof SignupValues>({
    full_name: values.full_name.trim() ? undefined : 'Full name is required.',
    email: validateEmail(values.email),
    phone: validateBdPhone(values.phone),
    password: validatePassword(values.password),
    re_password: !values.re_password
      ? 'Please confirm your password.'
      : values.re_password !== values.password
        ? "Passwords don't match."
        : undefined,
  });
}

export default function SignupScreen() {
  const router = useRouter();
  const { register } = useAuth();

  const [values, setValues] = useState<SignupValues>(EMPTY_VALUES);
  const [errors, setErrors] = useState<SignupErrors>({});
  const [formError, setFormError] = useState<string>();
  const [loading, setLoading] = useState(false);
  const [registeredEmail, setRegisteredEmail] = useState<string>();

  const goToLogin = () => {
    if (router.canGoBack()) router.back();
    else router.replace('/login');
  };

  const handleChange = (field: keyof SignupValues, value: string) => {
    setValues((prev) => ({ ...prev, [field]: value }));
    setErrors((prev) => ({ ...prev, [field]: undefined }));
  };

  const handleSubmit = async () => {
    const nextErrors = validate(values);
    setErrors(nextErrors);
    setFormError(undefined);
    if (Object.keys(nextErrors).length > 0) return;

    setLoading(true);
    try {
      await register({ ...values, full_name: values.full_name.trim(), phone: values.phone.trim() });
      if (REQUIRE_ACTIVATION) setRegisteredEmail(values.email.trim());
      else goToLogin();
    } catch (error) {
      const apiError = parseApiError(error);
      const serverErrors: SignupErrors = {};
      const otherMessages: string[] = [];
      for (const [field, message] of Object.entries(apiError.fieldErrors)) {
        if ((FIELDS as string[]).includes(field)) serverErrors[field as keyof SignupValues] = message;
        else otherMessages.push(message);
      }
      setErrors(serverErrors);
      // Field errors are shown under their inputs; only show the banner for anything else
      const hasFieldErrors = Object.keys(serverErrors).length > 0;
      setFormError(otherMessages[0] ?? (hasFieldErrors && apiError.status === 400 ? undefined : apiError.message));
    } finally {
      setLoading(false);
    }
  };

  if (registeredEmail) {
    return (
      <AuthLayout title="Almost there">
        <SignupSuccess email={registeredEmail} onGoToLogin={goToLogin} />
      </AuthLayout>
    );
  }

  return (
    <AuthLayout
      title="Create account"
      subtitle="Join RoadWatch to report road issues near you."
      footer={<AuthSwitchLink prompt="Already have an account?" actionLabel="Log in" onPress={goToLogin} />}>
      <FormError message={formError} />
      <SignupForm values={values} errors={errors} loading={loading} onChange={handleChange} onSubmit={handleSubmit} />
    </AuthLayout>
  );
}
