import { useState } from "react";
import { Pressable, Text, View } from "react-native";
import { Mic, Square } from "lucide-react-native";
import { ExpoSpeechRecognitionModule, useSpeechRecognitionEvent } from "expo-speech-recognition";

import { colors } from "@/theme/colors";

// The languages the user can speak, as Android speech locales
const LANGUAGES = [
    { code: "en-US", label: "English" },
    { code: "bn-BD", label: "বাংলা" },
];

// What to tell the user for the errors that can happen on a phone
const ERRORS: Record<string, string> = {
    "not-allowed": "Allow the microphone for RoadWatch in your phone settings.",
    "no-speech": "We didn't hear anything. Tap the mic and try again.",
    "network": "Speaking needs internet. Check your connection or type instead.",
    "language-not-supported": "This language isn't available on your phone. Try English.",
    "service-not-allowed": "Speech recognition is off on this phone. Please type instead.",
};

type Props = {
    onText: (text: string) => void; // called with each finished sentence the user said
};

/** A mic button that turns what the user says into text for the description */
export default function VoiceButton({ onText }: Props) {
    const [language, setLanguage] = useState("en-US");
    const [listening, setListening] = useState(false);
    const [heard, setHeard] = useState(""); // what it has heard so far, shown while the user speaks
    const [error, setError] = useState("");

    useSpeechRecognitionEvent("start", () => setListening(true));
    useSpeechRecognitionEvent("end", () => {
        setListening(false);
        setHeard("");
    });
    useSpeechRecognitionEvent("result", (event) => {
        const text = event.results[0]?.transcript ?? "";
        if (event.isFinal) {
            if (text.trim()) onText(text.trim());
            setHeard("");
        } else {
            setHeard(text);
        }
    });
    useSpeechRecognitionEvent("error", (event) => {
        // "aborted" only means it was stopped, so don't show it
        if (event.error === "aborted") return;
        setError(ERRORS[event.error] ?? "Speaking didn't work. Please type instead.");
    });

    async function startListening() {
        setError("");
        const permission = await ExpoSpeechRecognitionModule.requestPermissionsAsync();
        if (!permission.granted) {
            setError(ERRORS["not-allowed"]);
            return;
        }
        // Stops by itself when the user pauses; the final text comes in a "result" event
        ExpoSpeechRecognitionModule.start({ lang: language, interimResults: true, continuous: false });
    }

    return (
        <View className="gap-2">
            {/* Which language to listen for */}
            <View className="flex-row gap-2">
                {LANGUAGES.map((item) => (
                    <Pressable
                        key={item.code}
                        accessibilityRole="button"
                        accessibilityState={{ selected: language === item.code }}
                        disabled={listening}
                        onPress={() => setLanguage(item.code)}
                        className={`rounded-full border-[1.5px] px-3 py-1 ${
                            language === item.code ? "border-action bg-action-tint" : "border-field bg-card"
                        }`}
                    >
                        <Text className="text-small font-bold text-navy">{item.label}</Text>
                    </Pressable>
                ))}
            </View>

            <Pressable
                accessibilityRole="button"
                accessibilityLabel={listening ? "Stop listening" : "Speak the description"}
                onPress={listening ? () => ExpoSpeechRecognitionModule.stop() : startListening}
                className={`min-h-11 flex-row items-center justify-center gap-2 rounded-btn ${
                    listening ? "bg-danger" : "bg-action active:bg-action-pressed"
                }`}
            >
                {listening ? <Square size={18} color={colors.white} /> : <Mic size={18} color={colors.white} />}
                <Text className="text-body font-bold text-white">
                    {listening ? "Listening… tap to stop" : "Speak the description"}
                </Text>
            </Pressable>

            {/* Live text while the user speaks */}
            {heard ? <Text className="text-caption text-muted">{heard}</Text> : null}
            {error ? (
                <Text accessibilityLiveRegion="polite" className="text-caption text-danger-ink">
                    {error}
                </Text>
            ) : null}
        </View>
    );
}