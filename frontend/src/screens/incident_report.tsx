import { useState } from "react";
import { KeyboardAvoidingView, Pressable, ScrollView, Text, View } from "react-native";
import { router, useLocalSearchParams } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { ArrowLeft } from "lucide-react-native";

import { createIncident, improveReportText } from "@/api/incidents";
import CategoryPicker from "@/components/Incident_report/category_picker";
import LocationCard, { type Coordinates } from "@/components/Incident_report/location_card";
import PhotoAttachment from "@/components/Incident_report/photo_attachment";
import ReportSent from "@/components/Incident_report/report_sent";
import Banner from "@/components/ui/Banner";
import Button from "@/components/ui/Button";
import TextField from "@/components/ui/TextField";
import { getErrorMessage } from "@/utils/errors";
import { shrinkPhoto } from "@/utils/photo";
import { colors } from "@/theme/colors";
import VoiceHint from "@/components/Incident_report/voice_hint";

type Errors = {
    photo?: string;
    category?: string;
    title?: string;
    description?: string;
    location?: string;
};

export default function IncidentReportScreen() {
    const insets = useSafeAreaInsets();
    const params = useLocalSearchParams<{ photoUri?: string }>();

    // The router decodes %25 to %, which breaks the file path, so encode it again
    const photoUri = params.photoUri?.replace(/%/g, "%25");

    const [category, setCategory] = useState("");
    const [title, setTitle] = useState("");
    const [description, setDescription] = useState("");
    const [location, setLocation] = useState<Coordinates | null>(null);

    const [errors, setErrors] = useState<Errors>({});
    const [submitError, setSubmitError] = useState("");

    const [improving, setImproving] = useState(false);
    const [aiMessage, setAiMessage] = useState("");
    const [beforeAi, setBeforeAi] = useState<{ title: string; description: string } | null>(null);

    function takePhoto() {
        // The camera is the screen before this one
        if (router.canGoBack()) router.back();
        else router.replace("/camera");
    }

        // Sends what the user dictated and fills in the English title and description
    async function handleImprove() {
        setImproving(true);
        setAiMessage("");
        try {
            const result = await improveReportText({ text: description.trim(), category });
            setBeforeAi({ title, description });
            setTitle(result.title);
            setDescription(result.description);
            setAiMessage(result.source === "ai"
                ? "Rewritten in English by AI. Check it before you submit."
                : "The AI is busy, so we made a simple title. Edit it if needed.");
        } catch (error) {
            setAiMessage(getErrorMessage(error));
        } finally {
            setImproving(false);
        }
    }

    function undoImprove() {
        if (!beforeAi) return;
        setTitle(beforeAi.title);
        setDescription(beforeAi.description);
        setBeforeAi(null);
        setAiMessage("");
    }

    function handleSubmit() {
        const newErrors: Errors = {};
        if (!photoUri) newErrors.photo = "Take a photo of the problem.";
        if (!category) newErrors.category = "Choose a category.";
        if (!title.trim()) newErrors.title = "Write a short title.";
        if (!description.trim()) newErrors.description = "Describe the problem.";
        if (!location) newErrors.location = "We need your location.";

        setErrors(newErrors);
        setSubmitError("");
        if (!photoUri || !location || Object.keys(newErrors).length > 0) {
            setSubmitError("Please complete the fields marked in red.");
            return;
        }
        
        router.push({
            pathname: "/verification",
            params: {
                photoUri: photoUri!,
                category,
                title: title.trim(),
                description: description.trim(),
                latitude: String(location!.latitude),
                longitude: String(location!.longitude),
            },
        });
    }

    return (
        <KeyboardAvoidingView className="flex-1 bg-surface" behavior="padding">
            <ScrollView
                contentContainerClassName="gap-5 p-4 pb-8"
                // There is no header, so start the page just below the status bar
                contentContainerStyle={{ paddingTop: insets.top + 8 }}
                keyboardShouldPersistTaps="handled"
            >
                {/* Back button and title */}
                <View className="flex-row items-center">
                    <Pressable
                        accessibilityRole="button"
                        accessibilityLabel="Go back"
                        hitSlop={8}
                        onPress={() => router.back()}
                        className="h-10 w-10 items-center justify-center rounded-full bg-card shadow-sm active:bg-action-tint"
                    >
                        <ArrowLeft size={20} color={colors.navy} />
                    </Pressable>
                    <Text accessibilityRole="header" className="ml-3 text-title-l font-extrabold text-navy">
                        Report an incident
                    </Text>
                </View>

                <PhotoAttachment photoUri={photoUri} error={errors.photo} onTakePhoto={takePhoto} />

                <CategoryPicker selected={category} error={errors.category} onSelect={setCategory} />

                <VoiceHint />

                <TextField
                    label="Description"
                    value={description}
                    error={errors.description}
                    hint={`${description.length}/500`}
                    onChangeText={setDescription}
                    placeholder="Speak or type: what did you see? Can cars and rickshaws still pass?"
                    maxLength={500}
                    multiline
                    textAlignVertical="top"
                    style={{ minHeight: 112, paddingTop: 12 }}
                />

                {/* Needs at least 5 letters, like the backend */}
                <View className="flex-row gap-2">
                    <Button
                        title="Improve with AI"
                        variant="secondary"
                        size="small"
                        loading={improving}
                        disabled={description.trim().length < 5}
                        onPress={handleImprove}
                        className="flex-1"
                    />
                    {beforeAi ? <Button title="Undo" variant="ghost" size="small" onPress={undoImprove} /> : null}
                </View>

                {aiMessage ? <Banner variant="ai" message={aiMessage} /> : null}

                <TextField
                    label="Title"
                    value={title}
                    error={errors.title}
                    hint={`${title.length}/100`}
                    onChangeText={setTitle}
                    placeholder="e.g. Road flooded, knee-deep water"
                    maxLength={100}
                />

                <LocationCard location={location} error={errors.location} onFound={setLocation} />

                {submitError ? <Banner variant="error" message={submitError} /> : null}
                <Button title="Submit report" onPress={handleSubmit}/>
            </ScrollView>
        </KeyboardAvoidingView>
    );
}
