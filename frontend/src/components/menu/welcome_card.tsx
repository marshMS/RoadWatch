import { Text, View } from "react-native";

import AppLogo from "@/components/ui/AppLogo";
import Button from "@/components/ui/Button";

type Props = {
  onLogin: () => void;
  onSignup: () => void;
};

/** The card guests see at the top of the Menu: logo, a short message and the log in / sign up buttons */
export default function WelcomeCard({ onLogin, onSignup }: Props) {
  return (
    <View className="gap-4 rounded-btn bg-card p-4">
      <View className="flex-row items-center gap-3">
        <AppLogo />
        <View className="flex-1">
          <Text className="text-title-m font-bold text-navy">Welcome to RoadWatch</Text>
          <Text className="text-small text-muted">Log in to report and track road issues.</Text>
        </View>
      </View>

      <Button title="Log in" onPress={onLogin} />
      <Button title="Create account" variant="secondary" onPress={onSignup} />
    </View>
  );
}
