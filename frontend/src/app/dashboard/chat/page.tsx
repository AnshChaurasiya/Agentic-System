'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { Send, Bot, User as UserIcon, Sparkles } from 'lucide-react';

// Dummy data for demonstration
const DUMMY_AGENTS = [
  { id: '1', name: 'Python Assistant', icon: '🐍' },
  { id: '2', name: 'Content Writer', icon: '✍️' },
  { id: '3', name: 'Data Analyst', icon: '📊' },
];

const DUMMY_MESSAGES = [
  {
    id: '1',
    role: 'assistant',
    content: 'Hello! I\'m your Python Assistant. I can help you write clean, well-documented Python code, suggest optimizations, and explain complex concepts. How can I assist you today?',
    timestamp: new Date(Date.now() - 3600000),
  },
  {
    id: '2',
    role: 'user',
    content: 'Can you help me understand list comprehensions in Python?',
    timestamp: new Date(Date.now() - 3000000),
  },
  {
    id: '3',
    role: 'assistant',
    content: 'Of course! List comprehensions provide a concise way to create lists in Python. Here\'s the basic syntax:\n\n```python\n[expression for item in iterable if condition]\n```\n\nFor example:\n```python\n# Traditional approach\nsquares = []\nfor x in range(10):\n    squares.append(x**2)\n\n# List comprehension\nsquares = [x**2 for x in range(10)]\n```\n\nBoth create the same list, but the comprehension is more concise and often faster!',
    timestamp: new Date(Date.now() - 2900000),
  },
];

export default function ChatPage() {
  const [selectedAgent, setSelectedAgent] = useState(DUMMY_AGENTS[0]);
  const [messages, setMessages] = useState(DUMMY_MESSAGES);
  const [inputValue, setInputValue] = useState('');
  const [isTyping, setIsTyping] = useState(false);

  const handleSendMessage = () => {
    if (!inputValue.trim()) return;

    // Add user message
    const userMessage = {
      id: Date.now().toString(),
      role: 'user' as const,
      content: inputValue,
      timestamp: new Date(),
    };

    setMessages([...messages, userMessage]);
    setInputValue('');
    setIsTyping(true);

    // Simulate AI response
    setTimeout(() => {
      const aiMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant' as const,
        content: 'This is a dummy response. In the production version, this will be connected to your AI agent!',
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, aiMessage]);
      setIsTyping(false);
    }, 1500);
  };

  return (
    <div className="flex h-[calc(100vh-4rem)] gap-4">
      {/* Agents Sidebar */}
      <motion.div
        initial={{ opacity: 0, x: -20 }}
        animate={{ opacity: 1, x: 0 }}
        className="w-64 flex-shrink-0"
      >
        <Card className="h-full">
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-2">
              <Bot className="h-5 w-5" />
              Your Agents
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            {DUMMY_AGENTS.map((agent) => (
              <Button
                key={agent.id}
                variant={selectedAgent.id === agent.id ? 'default' : 'ghost'}
                className="w-full justify-start"
                onClick={() => setSelectedAgent(agent)}
              >
                <span className="text-xl mr-2">{agent.icon}</span>
                {agent.name}
              </Button>
            ))}
            <Button variant="outline" className="w-full" disabled>
              <Sparkles className="h-4 w-4 mr-2" />
              New Agent
            </Button>
          </CardContent>
        </Card>
      </motion.div>

      {/* Chat Area */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex-1 flex flex-col"
      >
        <Card className="flex-1 flex flex-col">
          {/* Chat Header */}
          <CardHeader className="border-b">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 text-white text-xl">
                  {selectedAgent.icon}
                </div>
                <div>
                  <CardTitle className="text-lg">{selectedAgent.name}</CardTitle>
                  <p className="text-sm text-muted-foreground">Active</p>
                </div>
              </div>
              <div className="text-sm text-muted-foreground">
                {messages.length} messages
              </div>
            </div>
          </CardHeader>

          {/* Messages Area */}
          <ScrollArea className="flex-1 p-4">
            <div className="space-y-4 max-w-4xl mx-auto">
              {messages.map((message, index) => (
                <motion.div
                  key={message.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.05 }}
                  className={`flex gap-3 ${
                    message.role === 'user' ? 'justify-end' : 'justify-start'
                  }`}
                >
                  {message.role === 'assistant' && (
                    <Avatar className="h-8 w-8 bg-gradient-to-br from-blue-500 to-purple-600">
                      <AvatarFallback className="bg-transparent text-white text-sm">
                        {selectedAgent.icon}
                      </AvatarFallback>
                    </Avatar>
                  )}
                  <div
                    className={`rounded-2xl px-4 py-3 max-w-[70%] ${
                      message.role === 'user'
                        ? 'bg-gradient-to-r from-blue-500 to-purple-600 text-white'
                        : 'bg-muted'
                    }`}
                  >
                    <pre className="whitespace-pre-wrap font-sans text-sm">
                      {message.content}
                    </pre>
                    <p className="text-xs opacity-70 mt-2">
                      {message.timestamp.toLocaleTimeString()}
                    </p>
                  </div>
                  {message.role === 'user' && (
                    <Avatar className="h-8 w-8 bg-gradient-to-br from-pink-500 to-orange-500">
                      <AvatarFallback className="bg-transparent text-white">
                        <UserIcon className="h-4 w-4" />
                      </AvatarFallback>
                    </Avatar>
                  )}
                </motion.div>
              ))}
              {isTyping && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="flex gap-3"
                >
                  <Avatar className="h-8 w-8 bg-gradient-to-br from-blue-500 to-purple-600">
                    <AvatarFallback className="bg-transparent text-white text-sm">
                      {selectedAgent.icon}
                    </AvatarFallback>
                  </Avatar>
                  <div className="rounded-2xl px-4 py-3 bg-muted">
                    <div className="flex gap-1">
                      <span className="animate-bounce">●</span>
                      <span className="animate-bounce delay-100">●</span>
                      <span className="animate-bounce delay-200">●</span>
                    </div>
                  </div>
                </motion.div>
              )}
            </div>
          </ScrollArea>

          {/* Input Area */}
          <CardContent className="border-t p-4">
            <div className="flex gap-2">
              <Input
                placeholder="Type your message..."
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
                className="flex-1"
              />
              <Button
                onClick={handleSendMessage}
                disabled={!inputValue.trim()}
                className="bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700"
              >
                <Send className="h-4 w-4" />
              </Button>
            </div>
            <p className="text-xs text-muted-foreground mt-2">
              💡 This is a demo UI. AI responses will be integrated in the next phase.
            </p>
          </CardContent>
        </Card>
      </motion.div>
    </div>
  );
}
