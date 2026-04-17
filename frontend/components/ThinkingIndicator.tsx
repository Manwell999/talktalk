import { View, Text } from "react-native";
import { getAgentColor } from "../constants/agents";

type Props = {
  agentName: string | null;
};

export function ThinkingIndicator({ agentName }: Props) {
  if (!agentName) return null;
  const color = getAgentColor(agentName);
  return (
    <View className="px-4 py-1">
      <Text style={{ color }} className="text-sm opacity-60 italic">
        {agentName} is thinking...
      </Text>
    </View>
  );
}
