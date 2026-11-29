import { useState } from "react";
import { KeyboardAvoidingView, ScrollView, Text } from "react-native";
import { router, useLocalSearchParams } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { createIncident } from "@/api/incidents";
import CategoryPicker from "@/components/Incident_report/category_picker";
import LocationCard, { type Coordinates } from "@/components/Incident_report/location_card";
import PhotoAttachment from "@/components/Incident_report/photo_attachment";
import ReportSent from "@/components/Incident_report/report_sent";
import Banner from "@/components/ui/Banner";
import Button from "@/components/ui/Button";
import TextField from "@/components/ui/TextField";
import { getErrorMessage } from "@/utils/errors";
import { shrinkPhoto } from "@/utils/photo";

const HEADER_HEIGHT = 64;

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
    const [submitting, setSubmitting] = useState(false);
    const [savedId, setSavedId] = useState<number | null>(null);

    function takePhoto() {
        // The camera is the screen before this one
        if (router.canGoBack()) router.back();
        else router.replace("/camera");
    }

    async function handleSubmit() {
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

        setSubmitting(true);
        try {
            const incident = await createIncident({
                title: title.trim(),
                description: description.trim(),
                category,
                photoUri: await shrinkPhoto(photoUri),
                latitude: location.latitude,
                longitude: location.longitude,
            });
            setSavedId(incident.id);
        } catch (error) {
            // Everything typed stays in the form, so the user can try again
            setSubmitError(getErrorMessage(error));
        } finally {
            setSubmitting(false);
        }
    }

    if (savedId !== null) {
        return (
            <ReportSent
                // Telling the map about the new report makes it load the incidents again
                onBackToMap={() => router.dismissTo({ pathname: "/", params: { reported: String(savedId) } })}
            />
        );
    }

    return (
        <KeyboardAvoidingView
            className="flex-1 bg-surface"
            behavior="padding"
            keyboardVerticalOffset={insets.top + HEADER_HEIGHT}
        >
            <ScrollView contentContainerClassName="gap-5 p-4 pb-8" keyboardShouldPersistTaps="handled">
                <Text accessibilityRole="header" className="text-title-l font-extrabold text-navy">
                    Report an incident
                </Text>

                <PhotoAttachment photoUri={photoUri} error={errors.photo} onTakePhoto={takePhoto} />

                <CategoryPicker selected={category} error={errors.category} onSelect={setCategory} />

                <TextField
                    label="Title"
                    value={title}
                    error={errors.title}
                    hint={`${title.length}/100`}
                    onChangeText={setTitle}
                    placeholder="e.g. Road flooded, knee-deep water"
                    maxLength={100}
                />

                <TextField
                    label="Description"
                    value={description}
                    error={errors.description}
                    hint={`${description.length}/500`}
                    onChangeText={setDescription}
                    placeholder="What did you see? Can cars and rickshaws still pass?"
                    maxLength={500}
                    multiline
                    textAlignVertical="top"
                    style={{ minHeight: 112, paddingTop: 12 }}
                />

                <LocationCard location={location} error={errors.location} onFound={setLocation} />

                {submitError ? <Banner variant="error" message={submitError} /> : null}
                <Button title="Submit report" onPress={handleSubmit} loading={submitting} />
            </ScrollView>
        </KeyboardAvoidingView>
    );
}
