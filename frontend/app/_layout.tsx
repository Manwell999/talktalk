import "../global.css";
import { Stack } from "expo-router";
import { View } from "react-native";

export default function RootLayout() {
  return (
    <View className="flex-1 bg-gray-950">
      <Stack screenOptions={{ headerShown: false }} />
    </View>
  );
}
