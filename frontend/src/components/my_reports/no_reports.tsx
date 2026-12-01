import { Text, View } from "react-native";
import { FileText } from "lucide-react-native";

import Button from "@/components/ui/Button";
import { colors } from "@/theme/colors";

type Props = {
  onReport: () => void;
};

/** Shown on My reports before the user has sent any report */
export default function NoReports({ onReport }: Props) {
  return (
    <View className="flex-1 items-center justify-center bg-surface p-8">
      <View className="mb-5 h-24 w-24 items-center justify-center rounded-full bg-action-tint">
        <FileText size={40} color={colors.action} />
      </View>

      <Text className="mb-2 text-title-l font-bold text-ink">No reports yet</Text>
      <Text className="mb-6 text-center text-body text-muted">
        When you report a road problem, it will show up here so you can follow it.
      </Text>

      <Button title="Report a problem" onPress={onReport} className="w-full" />
    </View>
  );
}
