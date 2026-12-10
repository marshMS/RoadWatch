import { Pressable } from "react-native";
import { useRouter } from "expo-router";
import { ArrowLeft } from "lucide-react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { colors } from "@/theme/colors";

/**
 * A round white button with an arrow that goes back to the previous screen.
 * It floats over the top-left corner of the screen, just below the status bar,
 * so the screen needs no header. Put it last inside the screen's outer View.
 */
export default function BackButton() {
  const router = useRouter();
  // The height of the phone's status bar
  const insets = useSafeAreaInsets();

  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel="Go back"
      hitSlop={8}
      onPress={() => router.back()}
      className="absolute left-4 h-10 w-10 items-center justify-center rounded-full bg-card shadow-md active:bg-action-tint"
      style={{ top: insets.top + 8 }}
    >
      <ArrowLeft size={20} color={colors.navy} />
    </Pressable>
  );
}
