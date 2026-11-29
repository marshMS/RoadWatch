import { useEffect, useState, useRef } from "react";
import { View } from "react-native";
import { useLocalSearchParams } from "expo-router";
import { File } from "expo-file-system";
import { fetch } from "expo/fetch";
import * as Loc from "expo-location";
import * as ImageManipulator from "expo-image-manipulator";
import { API_URL } from "@/api/client";

import Verifying from "@/components/verification/verifying";
import VerificationSuccess from "@/components/verification/verification_success";
import VerificationFailure from "@/components/verification/verification_failure";
import VerificationError from "@/components/verification/verification_error";

type VerificationStatus =
    | "verifying"
    | "MATCH"
    | "MISMATCH"
    | "UNCERTAIN"
    | "ERROR";


export default function VerificationScreen() {
    const { photoUri, category, description } =
        useLocalSearchParams<{
            photoUri: string;
            category: string;
            description: string;
        }>();

    const [status, setStatus] =
        useState<VerificationStatus>("verifying");

    const [reason, setReason] = useState("");

    const hasSubmitted = useRef(false);

    useEffect(() => {
        if (hasSubmitted.current) {
            return;
        }

        hasSubmitted.current = true;
        async function verifyReport() {
            console.log("VERIFY FUNCTION CALLED", Date.now());
            try {
                if (!photoUri || !category) {
                    throw new Error("Missing photo or incident category.");
                }

                const { status: permissionStatus } =
                    await Loc.requestForegroundPermissionsAsync();

                if (permissionStatus !== "granted") {
                    throw new Error("Location permission is required.");
                }

                const location = await Loc.getCurrentPositionAsync({
                    accuracy: Loc.Accuracy.Balanced,
                });

                const latitude = location.coords.latitude;
                const longitude = location.coords.longitude;

                const formData = new FormData();


                const safePhotoUri = photoUri.replace(/%/g, "%25");

                const compressedImage = await ImageManipulator.manipulateAsync(
                    safePhotoUri,
                    [],
                    {
                        compress: 0.7,
                        format: ImageManipulator.SaveFormat.JPEG,
                    }
                );

                console.log("Compressed image URI:", compressedImage.uri);

                const imageFile = new File(compressedImage.uri);
                console.log("Compressed file exists:", imageFile.exists);
                console.log("Compressed file size:", imageFile.size);


                console.log("Safe photo URI:", safePhotoUri);
                console.log("File exists:", imageFile.exists);
                console.log("File size:", imageFile.size);

                formData.append("image", imageFile);

                formData.append("category", category);

                formData.append("description", description || "");
                formData.append("latitude", String(latitude));
                formData.append("longitude", String(longitude));

                const response = await fetch(
                    `${API_URL}/api/validate/`,
                    {
                        method: "POST",
                        body: formData,
                    }
                );

                const result = await response.json();

                console.log("Backend response:", result);
                console.log("File size:", imageFile.size);

                if (!response.ok) {
                    throw new Error(
                        result.error || "AI verification service failed."
                    );
                }

                setReason(result.reason || "");

                if (
                    ["MATCH", "MISMATCH", "UNCERTAIN"].includes(
                        result.verdict
                    )
                ) {
                    setStatus(result.verdict);
                } else {
                    throw new Error("Invalid verification response.");
                }
            } catch (error) {
                setReason(
                    error instanceof Error
                        ? error.message
                        : "Something went wrong."
                );

                setStatus("ERROR");
            }
        }

        verifyReport();
    }, [photoUri, category, description]);

    return (
        <View className="flex-1 bg-gray-950">
            {status === "verifying" && <Verifying />}

            {status === "MATCH" && <VerificationSuccess />}

            {(status === "MISMATCH" || status === "UNCERTAIN") && (
                <VerificationFailure
                    verdict={status}
                    reason={reason}
                />
            )}

            {status === "ERROR" && (
                <VerificationError message={reason} />
            )}
        </View>
    );
}