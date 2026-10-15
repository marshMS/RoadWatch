import type { ReactNode } from 'react';
import { KeyboardAvoidingView, Platform, ScrollView, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

type Props = {
  title: string;
  subtitle?: string;
  children: ReactNode;
  footer?: ReactNode;
};

/** Shared shell for the logged-out screens: title, white card, optional footer */
export default function AuthLayout({ title, subtitle, children, footer }: Props) {
  return (
    <View className="flex-1 bg-brand-bg">
      <SafeAreaView style={{ flex: 1 }}>
        <KeyboardAvoidingView
          style={{ flex: 1 }}
          behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
          <ScrollView
            keyboardShouldPersistTaps="handled"
            contentContainerClassName="flex-grow justify-center px-5 py-10">
            <View className="mb-6 gap-2">
              <Text className="text-3xl font-bold text-brand-navy">{title}</Text>
              {subtitle ? <Text className="text-base text-slate-600">{subtitle}</Text> : null}
            </View>
            <View className="gap-4 rounded-xl border border-brand-border bg-white p-5">{children}</View>
            {footer ? <View className="mt-6 items-center">{footer}</View> : null}
          </ScrollView>
        </KeyboardAvoidingView>
      </SafeAreaView>
    </View>
  );
}
