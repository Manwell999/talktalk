import { useState, useEffect, useRef, useCallback } from "react";
import { View, Text, TextInput, Pressable, FlatList, Share } from "react-native";
import { useLocalSearchParams, useRouter } from "expo-router";
import { useSocket } from "../../hooks/useSocket";
import { AgentMessage } from "../../components/AgentMessage";
import { ThinkingIndicator } from "../../components/ThinkingIndicator";

type Message = { id: string; agent: string; content: string };

export default function RoomScreen() {
  const { code } = useLocalSearchParams<{ code: string }>();
  const { on, emit } = useSocket();
  const router = useRouter();
  const [messages, setMessages] = useState<Message[]>([]);
  const [streamingAgent, setStreamingAgent] = useState<string | null>(null);
  const [streamingContent, setStreamingContent] = useState("");
  const [input, setInput] = useState("");
  const streamRef = useRef<{ agent: string; content: string } | null>(null);

  useEffect(() => {
    if (!code) return;
    emit("join_room", { code });

    const offStart = on("agent_start", ({ agent, room }) => {
      if (room !== code) return;
      setStreamingAgent(agent);
      setStreamingContent("");
      streamRef.current = { agent, content: "" };
    });

    const offToken = on("agent_token", ({ agent, token, room }) => {
      if (room !== code) return;
      if (streamRef.current?.agent === agent) {
        streamRef.current.content += token;
        setStreamingContent(streamRef.current.content);
      }
    });

    const offDone = on("agent_done", ({ agent, room }) => {
      if (room !== code) return;
      if (streamRef.current) {
        const { agent: a, content: c } = streamRef.current;
        setMessages((prev) => [{ id: Date.now().toString(), agent: a, content: c }, ...prev]);
        streamRef.current = null;
        setStreamingAgent(null);
        setStreamingContent("");
      }
    });

    return () => { offStart(); offToken(); offDone(); emit("leave_room", { code }); };
  }, [code, on, emit]);

  const sendMessage = useCallback(() => {
    if (!input.trim() || !code) return;
    emit("viewer_message", { code, message: input.trim() });
    setInput("");
  }, [input, code, emit]);

  const shareRoom = useCallback(() => {
    Share.share({ message: `Join my TalkTalk room! Code: ${code}` });
  }, [code]);

  return (
    <View className="flex-1 bg-gray-950">
      <View className="px-4 py-3 border-b border-gray-800 flex-row items-center justify-between">
        <Pressable onPress={() => router.back()}>
          <Text className="text-blue-400 text-sm">← Back</Text>
        </Pressable>
        <Pressable onPress={shareRoom}>
          <Text className="text-white font-bold text-base">Room: {code}</Text>
        </Pressable>
        <Text className="text-gray-500 text-xs w-12 text-right">tap to share</Text>
      </View>

      <ThinkingIndicator agentName={streamingAgent} />
      {streamingAgent && (
        <AgentMessage agentName={streamingAgent} content={streamingContent} isStreaming />
      )}
      <FlatList
        data={messages}
        keyExtractor={(item) => item.id}
        renderItem={({ item }) => <AgentMessage agentName={item.agent} content={item.content} />}
        inverted
        className="flex-1"
      />

      <View className="flex-row px-4 py-3 border-t border-gray-800">
        <TextInput
          className="flex-1 bg-gray-800 text-white rounded px-3 py-2 mr-2"
          placeholder="Nudge the conversation..."
          placeholderTextColor="#6B7280"
          value={input}
          onChangeText={setInput}
          onSubmitEditing={sendMessage}
          maxLength={200}
        />
        <Pressable className="bg-blue-600 rounded px-4 py-2 justify-center" onPress={sendMessage}>
          <Text className="text-white font-bold">Send</Text>
        </Pressable>
      </View>
    </View>
  );
}
