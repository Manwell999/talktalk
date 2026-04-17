import { useState, useCallback } from "react";
import { View, Text, TextInput, FlatList, Pressable, KeyboardAvoidingView, Platform } from "react-native";

type ChatMessage = { id: string; name: string; message: string };

type Props = {
  messages: ChatMessage[];
  onSend: (name: string, message: string) => void;
};

export function ViewerChat({ messages, onSend }: Props) {
  const [text, setText] = useState("");
  const [name, setName] = useState("");
  const [nameSet, setNameSet] = useState(false);

  const handleSend = useCallback(() => {
    if (!text.trim() || !name.trim()) return;
    onSend(name.trim(), text.trim());
    setText("");
  }, [text, name, onSend]);

  if (!nameSet) {
    return (
      <View className="flex-1 bg-gray-900 p-4 justify-center">
        <Text className="text-white text-base mb-2">Pick a display name to chat</Text>
        <TextInput
          className="bg-gray-800 text-white rounded px-3 py-2 mb-3"
          placeholder="Your name..."
          placeholderTextColor="#6B7280"
          value={name}
          onChangeText={setName}
          maxLength={20}
        />
        <Pressable
          className="bg-blue-600 rounded px-4 py-2 items-center"
          onPress={() => name.trim() && setNameSet(true)}
        >
          <Text className="text-white font-bold">Join Chat</Text>
        </Pressable>
      </View>
    );
  }

  return (
    <KeyboardAvoidingView
      className="flex-1 bg-gray-900"
      behavior={Platform.OS === "ios" ? "padding" : undefined}
    >
      <FlatList
        data={messages}
        keyExtractor={(item) => item.id}
        renderItem={({ item }) => (
          <View className="px-3 py-1">
            <Text className="text-gray-400 text-xs">
              <Text className="text-blue-400 font-semibold">{item.name}: </Text>
              {item.message}
            </Text>
          </View>
        )}
        className="flex-1"
        inverted
      />
      <View className="flex-row px-3 py-2 border-t border-gray-700">
        <TextInput
          className="flex-1 bg-gray-800 text-white rounded px-3 py-2 mr-2 text-sm"
          placeholder="Say something..."
          placeholderTextColor="#6B7280"
          value={text}
          onChangeText={setText}
          onSubmitEditing={handleSend}
          maxLength={200}
        />
        <Pressable className="bg-blue-600 rounded px-3 py-2 justify-center" onPress={handleSend}>
          <Text className="text-white font-bold">Send</Text>
        </Pressable>
      </View>
    </KeyboardAvoidingView>
  );
}
