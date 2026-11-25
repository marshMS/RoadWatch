import { styled } from 'nativewind';
import type { ReactNode } from 'react';
import { KeyboardAvoidingView, Platform, ScrollView, View } from 'react-native';
import { SafeAreaView as BaseSafeAreaView } from 'react-native-safe-area-context';

// NativeWind only maps className on core React Native components, so wrap the
// third-party SafeAreaView once to make `className` work on it
const SafeAreaView = styled(BaseSafeAreaView);

type Props = {
  children: ReactNode;
  /** false for map screens and fixed layouts that manage their own scrolling */
  scroll?: boolean;
  /** true for forms, so the keyboard doesn't cover the inputs */
  keyboard?: boolean;
  /** Overrides the default content padding/gaps */
  contentClassName?: string;
  /** Fixed bar above the content (e.g. <AppBar />); it doesn't scroll */
  header?: ReactNode;
};

/** Outer wrapper for every screen (CLAUDE.md §4.4) */
export default function Screen({
  children,
  scroll = true,
  keyboard = false,
  contentClassName = 'px-4 py-4 gap-3',
  header,
}: Props) {
  const content = scroll ? (
    <ScrollView contentContainerClassName={`grow ${contentClassName}`} keyboardShouldPersistTaps="handled">
      {children}
    </ScrollView>
  ) : (
    <View className={`flex-1 ${contentClassName}`}>{children}</View>
  );

  return (
    <SafeAreaView className="flex-1 bg-surface">
      {header}
      {keyboard ? (
        <KeyboardAvoidingView className="flex-1" behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
          {content}
        </KeyboardAvoidingView>
      ) : (
        content
      )}
    </SafeAreaView>
  );
}
