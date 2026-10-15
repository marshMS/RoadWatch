import { Text, View } from 'react-native';

import Button from '@/components/ui/Button';

type Props = {
  prompt: string;
  actionLabel: string;
  onPress: () => void;
};

/** "Don't have an account? Create account" style footer link */
export default function AuthSwitchLink({ prompt, actionLabel, onPress }: Props) {
  return (
    <View className="flex-row items-center">
      <Text className="text-sm text-slate-600">{prompt}</Text>
      <Button variant="link" title={actionLabel} onPress={onPress} />
    </View>
  );
}
