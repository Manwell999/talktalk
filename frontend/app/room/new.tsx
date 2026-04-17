import { useEffect } from "react";
import { View, Text } from "react-native";
import { useRouter } from "expo-router";
import { useSocket } from "../../hooks/useSocket";

export default function NewRoom() {
  const { on, emit } = useSocket();
  const router = useRouter();

  useEffect(() => {
    emit("create_room");
    const off = on("room_created", ({ code }) => {
      router.replace(`/room/${code}`);
    });
    return off;
  }, [on, emit, router]);

  return (
    <View className="flex-1 bg-gray-950 items-center justify-center">
      <Text className="text-white text-base">Creating room...</Text>
    </View>
  );
}
