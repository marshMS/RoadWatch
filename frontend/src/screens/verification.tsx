import { useEffect, useState, useRef } from "react";
import { View } from "react-native";
import { useLocalSearchParams } from "expo-router";
import * as ImageManipulator from "expo-image-manipulator";
import { createIncident } from "@/api/incidents";
import { isAxiosError } from "axios";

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
    const { photoUri, category, title, description, latitude, longitude } =
        useLocalSearchParams<{
            photoUri: string;
            category: string;
            title: string;
            description: string;
            latitude: string;
            longitude: string;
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
                if (!photoUri || !category || !latitude || !longitude) {
                    throw new Error("Missing required incident information.");
                }


                const safePhotoUri = photoUri.replace(/%/g, "%25");

                const compressedImage = await ImageManipulator.manipulateAsync(
                    safePhotoUri,
                    [],
                    {
                        compress: 0.7,
                        format: ImageManipulator.SaveFormat.JPEG,
                    }
                );

                await createIncident({
                    title: title || "",
                    description: description || "",
                    category,
                    photoUri: compressedImage.uri,
                    latitude: Number(latitude),
                    longitude: Number(longitude),
                });

                setReason("");
                setStatus("MATCH");

            } catch (error) {
                if (isAxiosError(error)) {
                    const data = error.response?.data;
                    const verification = data?.verification;

                    if (
                        verification &&
                        ["MISMATCH", "UNCERTAIN"].includes(verification.status)
                    ) {
                        setReason(verification.reason || "Image verification failed.");
                        setStatus(verification.status);
                        return;
                    }

                    setReason(
                        data?.detail ||
                        data?.error ||
                        error.message ||
                        "Incident submission failed."
                    );
                } else {
                    setReason(
                        error instanceof Error
                            ? error.message
                            : "Something went wrong."
                    );
                }

                setStatus("ERROR");
            }
        }

        verifyReport();
    }, [photoUri, category, title, description, latitude, longitude]);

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