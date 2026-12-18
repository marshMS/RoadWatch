import { Text } from "react-native";

type Props = {
  title: string; // e.g. "Shortcuts"
};

/** The heading above each section of the Menu screen */
export default function SectionTitle({ title }: Props) {
  return <Text className="text-title-m font-bold text-ink">{title}</Text>;
}
