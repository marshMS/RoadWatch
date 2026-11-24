import { useState, useEffect } from "react";
import { View, Text, ScrollView } from "react-native";
import { router, useLocalSearchParams } from "expo-router";

import PhotoAttachment from "@/components/Incident_report/photo_attachment";
import CategoryPicker from "@/components/Incident_report/category_picker";
import DescriptionInput from "@/components/Incident_report/description";
import SubmitButton from "@/components/Incident_report/submit_button";

export default function Incident_Report(){

    const { photoUri: paramPhotoUri } = useLocalSearchParams<{
        photoUri?: string;
    }>();
    console.log("Photo URI received by report:", paramPhotoUri);


    const [photoUri, setPhotoUri] = useState<string | null>(
    typeof paramPhotoUri === "string"
        ? paramPhotoUri.replace(/%/g, "%25")
        : null
    );

    useEffect(() => {
        if (typeof paramPhotoUri === "string") {
            setPhotoUri(paramPhotoUri.replace(/%/g, "%25"));
        }
    }, [paramPhotoUri]);

    const [selectedCategory, setSelectedCategory] = useState("");
    const [description, setDescription] = useState("");

    const canSubmit =
        photoUri !== null &&
        selectedCategory !== "" &&
        description.trim().length > 0;


    function handleSubmit() {
        if (!canSubmit) return;

        const categoryMap: Record<string, string> = {
            "Pothole": "pothole",
            "Road Damage": "broken_road",
            "Waterlogging": "waterlogging",
            "Open Drain": "open_drain",
        };

        router.replace({
            pathname: "/verification",
            params: {
                photoUri,
                category: categoryMap[selectedCategory],
                description: description.trim(),
            },
        });
    }


    return (
        <View className="flex-1 bg-gray-950">
            <ScrollView
                className="flex-1"
                contentContainerClassName="gap-6 p-5"
                keyboardShouldPersistTaps="handled"
            >
                <Text className="text-2xl font-bold text-white">
                    Report an Incident
                </Text>

                <PhotoAttachment photoUri={photoUri} />

                <CategoryPicker
                    selectedCategory={selectedCategory}
                    onSelectCategory={setSelectedCategory}
                />

                <DescriptionInput
                    description={description}
                    onChangeDescription={setDescription}
                />

                <SubmitButton
                    disabled={!canSubmit}
                    onPress={handleSubmit}
                />
            </ScrollView>
        </View>
    );
}
