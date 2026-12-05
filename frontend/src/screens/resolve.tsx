import { useState } from "react";
import { ActivityIndicator, Text, View } from "react-native";
import { useLocalSearchParams, useRouter } from "expo-router";

import MainCam from "@/components/camera/main_cam";
import ResolveAnswer from "@/components/resolve/resolve_answer";
import Banner from "@/components/ui/Banner";
import Button from "@/components/ui/Button";
import { resolveIncident } from "@/api/incidents";
import { ResolveResult } from "@/types/incident";
import { getErrorMessage } from "@/utils/errors";
import { shrinkPhoto } from "@/utils/photo";
import { colors } from "@/theme/colors";

// The screen goes through these steps, one at a time
type Step = "camera" | "checking" | "answer" | "error";

/**
 * Resolve an incident: take a photo of the place now, send it,
 * and show whether the AI agrees the problem is fixed.
 * Opened from the incident details page and from My reports, e.g. /resolve/12
 */
export default function ResolveScreen() {
  const router = useRouter();
  const { id } = useLocalSearchParams<{ id: string }>();

  const [step, setStep] = useState<Step>("camera");
  const [result, setResult] = useState<ResolveResult | null>(null);
  const [error, setError] = useState("");

  // Called with the photo after the user taps "Use photo" in the camera
  async function sendPhoto(photoUri: string) {
    setStep("checking");
    try {
      const smallPhoto = await shrinkPhoto(photoUri); // smaller, so it uploads quickly
      setResult(await resolveIncident(Number(id), smallPhoto));
      setStep("answer");
    } catch (err) {
      setError(getErrorMessage(err));
      setStep("error");
    }
  }

  // Step 1: take the photo
  if (step === "camera") {
    return <MainCam onUsePhoto={sendPhoto} />;
  }

  // Step 2: wait while the AI looks at it
  if (step === "checking") {
    return (
      <View className="flex-1 items-center justify-center bg-surface p-6">
        <ActivityIndicator size="large" color={colors.action} />
        <Text className="mt-4 text-title-m font-bold text-navy">Checking your photo…</Text>
        <Text className="mt-1 text-center text-body text-muted">
          We're comparing it with the original report. This can take a few seconds.
        </Text>
      </View>
    );
  }

  // Step 3: the AI answered
  if (step === "answer" && result) {
    return <ResolveAnswer result={result} onDone={() => router.back()} onTryAgain={() => setStep("camera")} />;
  }

  // Something went wrong before the AI could answer (no internet, server problem, ...)
  return (
    <View className="flex-1 justify-center gap-3 bg-surface p-6">
      <Banner variant="error" message={error} />
      <Button title="Try again" onPress={() => setStep("camera")} />
      <Button title="Cancel" variant="secondary" onPress={() => router.back()} />
    </View>
  );
}
