import { View, Text } from "react-native";
import { getAgentColor } from "../constants/agents";

type Props = {
  agentName: string;
  content: string;
  isStreaming?: boolean;
};

export function AgentMessage({ agentName, content, isStreaming }: Props) {
  const color = getAgentColor(agentName);
  return (
    <View className="mb-3 px-4">
      <Text style={{ color }} className="text-sm font-bold mb-1">
        {agentName}
      </Text>
      <Text className="text-white text-base leading-6">
        {content}
        {isStreaming && <Text style={{ color }} className="opacity-70">▍</Text>}
      </Text>
    </View>
  );
}
