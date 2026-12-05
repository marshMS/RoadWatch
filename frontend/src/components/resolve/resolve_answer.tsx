import { ReactNode } from "react";
import { Text, View } from "react-native";
import { CircleAlert, CircleCheck, CircleHelp, MapPinOff } from "lucide-react-native";

import Button from "@/components/ui/Button";
import { ResolveResult, ResolveStatus } from "@/types/incident";
import { colors } from "@/theme/colors";

// The title and icon for each answer the AI can give
const ANSWERS: Record<ResolveStatus, { title: string; icon: ReactNode; circle: string }> = {
  RESOLVED: {
    title: "Marked as resolved",
    icon: <CircleCheck size={44} color={colors.successInk} />,
    circle: "bg-success-tint",
  },
  NOT_RESOLVED: {
    title: "The problem is still there",
    icon: <CircleAlert size={44} color={colors.warningInk} />,
    circle: "bg-warning-tint",
  },
  DIFFERENT_PLACE: {
    title: "This doesn't look like the same place",
    icon: <MapPinOff size={44} color={colors.dangerInk} />,
    circle: "bg-danger-tint",
  },
  UNCERTAIN: {
    title: "We couldn't tell from this photo",
    icon: <CircleHelp size={44} color={colors.navy} />,
    circle: "bg-action-tint",
  },
};

type Props = {
  result: ResolveResult;
  onDone: () => void;      // go back to the incident
  onTryAgain: () => void;  // open the camera again
};

/** Shows what the AI decided about the resolve photo */
export default function ResolveAnswer({ result, onDone, onTryAgain }: Props) {
  const answer = ANSWERS[result.verification.status];

  return (
    <View className="flex-1 justify-center bg-surface p-6">
      <View className="items-center">
        <View className={`h-24 w-24 items-center justify-center rounded-full ${answer.circle}`}>{answer.icon}</View>
        <Text className="mt-5 text-center text-title-l font-extrabold text-navy">{answer.title}</Text>
        {/* The AI's own explanation */}
        <Text className="mt-2 text-center text-body text-muted">{result.verification.reason}</Text>
      </View>

      <View className="mt-8 gap-3">
        {result.resolved ? (
          <Button title="Done" onPress={onDone} />
        ) : (
          <>
            <Button title="Take another photo" onPress={onTryAgain} />
            <Button title="Cancel" variant="secondary" onPress={onDone} />
          </>
        )}
      </View>
    </View>
  );
}
