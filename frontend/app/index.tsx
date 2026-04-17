import { useState, useEffect, useRef, useCallback } from "react";
import { View, FlatList, useWindowDimensions, Pressable, Text } from "react-native";
import { useSocket } from "../hooks/useSocket";
import { AgentMessage } from "../components/AgentMessage";
import { ThinkingIndicator } from "../components/ThinkingIndicator";
import { ViewerChat } from "../components/ViewerChat";
import { useRouter } from "expo-router";

type Message = { id: string; agent: string; content: string };
type ChatMsg = { id: string; name: string; message: string };

export default function HomeScreen() {
  const { on, emit } = useSocket();
  const [messages, setMessages] = useState<Message[]>([]);
  const [streamingAgent, setStreamingAgent] = useState<string | null>(null);
  const [streamingContent, setStreamingContent] = useState("");
  const [chatMessages, setChatMessages] = useState<ChatMsg[]>([]);
  const [chatVisible, setChatVisible] = useState(false);
  const { width } = useWindowDimensions();
  const isWide = width >= 768;
  const router = useRouter();
  const streamRef = useRef<{ agent: string; content: string } | null>(null);

  useEffect(() => {
    emit("join_broadcast");
    emit("join_viewer_chat");

    const offStart = on("agent_start", ({ agent }) => {
      setStreamingAgent(agent);
      setStreamingContent("");
      streamRef.current = { agent, content: "" };
    });

    const offToken = on("agent_token", ({ agent, token }) => {
      if (streamRef.current && streamRef.current.agent === agent) {
        streamRef.current.content += token;
        setStreamingContent(streamRef.current.content);
      }
    });

    const offDone = on("agent_done", ({ agent }) => {
      if (streamRef.current) {
        const { agent: a, content: c } = streamRef.current;
        setMessages((prev) => [
          { id: Date.now().toString(), agent: a, content: c },
          ...prev,
        ]);
        streamRef.current = null;
        setStreamingAgent(null);
        setStreamingContent("");
      }
    });

    const offChat = on("viewer_chat_message", ({ name, message }) => {
      setChatMessages((prev) => [
        { id: Date.now().toString(), name, message },
        ...prev,
      ]);
    });

    return () => { offStart(); offToken(); offDone(); offChat(); };
  }, [on, emit]);

  const handleSendChat = useCallback((name: string, message: string) => {
    emit("viewer_chat", { name, message });
  }, [emit]);

  const agentArea = (
    <View className="flex-1 bg-gray-950">
      <View className="px-4 py-3 border-b border-gray-800 flex-row justify-between items-center">
        <Text className="text-white font-bold text-lg">TalkTalk</Text>
        <Pressable
          className="bg-gray-800 rounded px-3 py-1"
          onPress={() => router.push("/room/new")}
        >
          <Text className="text-white text-sm">Private Room</Text>
        </Pressable>
      </View>
      <ThinkingIndicator agentName={streamingAgent} />
      {streamingAgent && (
        <AgentMessage agentName={streamingAgent} content={streamingContent} isStreaming />
      )}
      <FlatList
        data={messages}
        keyExtractor={(item) => item.id}
        renderItem={({ item }) => (
          <AgentMessage agentName={item.agent} content={item.content} />
        )}
        inverted
        className="flex-1"
      />
    </View>
  );

  if (isWide) {
    return (
      <View className="flex-1 flex-row">
        <View className="flex-1">{agentArea}</View>
        <View className="w-72 border-l border-gray-800">
          <ViewerChat messages={chatMessages} onSend={handleSendChat} />
        </View>
      </View>
    );
  }

  return (
    <View className="flex-1">
      {agentArea}
      <Pressable
        className="bg-gray-800 border-t border-gray-700 py-2 items-center"
        onPress={() => setChatVisible(!chatVisible)}
      >
        <Text className="text-gray-400 text-sm">
          {chatVisible ? "Hide Chat ▼" : "Viewer Chat ▲"}
        </Text>
      </Pressable>
      {chatVisible && (
        <View className="h-64">
          <ViewerChat messages={chatMessages} onSend={handleSendChat} />
        </View>
      )}
    </View>
  );
}
