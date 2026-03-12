'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { 
  Bot, 
  Plus, 
  Search, 
  MessageSquare, 
  Settings,
  Play,
  MoreVertical 
} from 'lucide-react';

// Dummy agents data
const DUMMY_AGENTS = [
  {
    id: '1',
    name: 'Python Assistant',
    description: 'Expert Python coding assistant that helps write clean, well-documented code following PEP 8 standards.',
    icon: '🐍',
    model: 'Llama-3-8B-Q4',
    status: 'active',
    conversations: 12,
    lastUsed: '2 hours ago',
    tags: ['coding', 'python', 'development'],
  },
  {
    id: '2',
    name: 'Content Writer',
    description: 'Creative writing assistant for blog posts, articles, and marketing copy with SEO optimization.',
    icon: '✍️',
    model: 'Mistral-7B-Instruct',
    status: 'active',
    conversations: 8,
    lastUsed: '1 day ago',
    tags: ['writing', 'content', 'seo'],
  },
  {
    id: '3',
    name: 'Data Analyst',
    description: 'Analyzes datasets, generates insights, and creates visualizations for data-driven decisions.',
    icon: '📊',
    model: 'Claude-3-Sonnet',
    status: 'active',
    conversations: 5,
    lastUsed: '3 days ago',
    tags: ['data', 'analytics', 'visualization'],
  },
  {
    id: '4',
    name: 'Customer Support',
    description: 'Friendly customer support agent that handles inquiries with empathy and provides quick solutions.',
    icon: '💬',
    model: 'GPT-4-Turbo',
    status: 'inactive',
    conversations: 24,
    lastUsed: '1 week ago',
    tags: ['support', 'customer-service'],
  },
  {
    id: '5',
    name: 'Research Assistant',
    description: 'Helps with academic research, summarizes papers, and provides citations.',
    icon: '🔬',
    model: 'Llama-3-70B-Q4',
    status: 'active',
    conversations: 15,
    lastUsed: '5 hours ago',
    tags: ['research', 'academic', 'papers'],
  },
  {
    id: '6',
    name: 'Code Reviewer',
    description: 'Reviews code for bugs, security issues, and suggests improvements with detailed explanations.',
    icon: '🔍',
    model: 'Phi-3-Medium',
    status: 'active',
    conversations: 7,
    lastUsed: '1 day ago',
    tags: ['coding', 'review', 'security'],
  },
];

const fadeInUp = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0 },
  transition: { duration: 0.4 }
};

export default function AgentsPage() {
  const [searchQuery, setSearchQuery] = useState('');
  const [filterStatus, setFilterStatus] = useState<'all' | 'active' | 'inactive'>('all');

  const filteredAgents = DUMMY_AGENTS.filter((agent) => {
    const matchesSearch = agent.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         agent.description.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesFilter = filterStatus === 'all' || agent.status === filterStatus;
    return matchesSearch && matchesFilter;
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <motion.div {...fadeInUp} className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">AI Agents</h1>
          <p className="text-muted-foreground mt-1">
            Create and manage your intelligent AI agents
          </p>
        </div>
        <Button className="bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 shadow-md" disabled>
          <Plus className="h-4 w-4 mr-2" />
          Create Agent
        </Button>
      </motion.div>

      {/* Filters */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="flex flex-col sm:flex-row gap-4"
      >
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Search agents..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pl-9"
          />
        </div>
        <div className="flex gap-2">
          <Button
            variant={filterStatus === 'all' ? 'default' : 'outline'}
            onClick={() => setFilterStatus('all')}
          >
            All
          </Button>
          <Button
            variant={filterStatus === 'active' ? 'default' : 'outline'}
            onClick={() => setFilterStatus('active')}
          >
            Active
          </Button>
          <Button
            variant={filterStatus === 'inactive' ? 'default' : 'outline'}
            onClick={() => setFilterStatus('inactive')}
          >
            Inactive
          </Button>
        </div>
      </motion.div>

      {/* Stats */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="grid gap-4 md:grid-cols-4"
      >
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Agents</CardTitle>
            <Bot className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{DUMMY_AGENTS.length}</div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active Agents</CardTitle>
            <Play className="h-4 w-4 text-green-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {DUMMY_AGENTS.filter(a => a.status === 'active').length}
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Conversations</CardTitle>
            <MessageSquare className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {DUMMY_AGENTS.reduce((sum, a) => sum + a.conversations, 0)}
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Models Used</CardTitle>
            <Settings className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {new Set(DUMMY_AGENTS.map(a => a.model)).size}
            </div>
          </CardContent>
        </Card>
      </motion.div>

      {/* Agents Grid */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.3 }}
        className="grid gap-6 md:grid-cols-2 lg:grid-cols-3"
      >
        {filteredAgents.map((agent, index) => (
          <motion.div
            key={agent.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 + index * 0.05 }}
          >
            <Card className="h-full hover:shadow-lg transition-shadow group">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div className="flex items-center gap-3">
                    <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br from-blue-500 to-purple-600 text-white text-2xl shadow-md group-hover:scale-105 transition-transform">
                      {agent.icon}
                    </div>
                    <div>
                      <CardTitle className="text-lg">{agent.name}</CardTitle>
                      <Badge
                        variant={agent.status === 'active' ? 'default' : 'secondary'}
                        className="mt-1"
                      >
                        {agent.status}
                      </Badge>
                    </div>
                  </div>
                  <Button variant="ghost" size="icon" className="h-8 w-8">
                    <MoreVertical className="h-4 w-4" />
                  </Button>
                </div>
                <CardDescription className="line-clamp-2 mt-3">
                  {agent.description}
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex flex-wrap gap-2">
                  {agent.tags.map((tag) => (
                    <Badge key={tag} variant="outline" className="text-xs">
                      {tag}
                    </Badge>
                  ))}
                </div>
                <div className="space-y-2 text-sm text-muted-foreground">
                  <div className="flex justify-between">
                    <span>Model:</span>
                    <span className="font-medium text-foreground">{agent.model}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Conversations:</span>
                    <span className="font-medium text-foreground">{agent.conversations}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Last used:</span>
                    <span className="font-medium text-foreground">{agent.lastUsed}</span>
                  </div>
                </div>
                <div className="flex gap-2 pt-2">
                  <Button variant="outline" className="flex-1" asChild>
                    <Link href={`/dashboard/chat?agent=${agent.id}`}>
                      <MessageSquare className="h-4 w-4 mr-2" />
                      Chat
                    </Link>
                  </Button>
                  <Button variant="outline" size="icon" disabled>
                    <Settings className="h-4 w-4" />
                  </Button>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </motion.div>

      {filteredAgents.length === 0 && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="text-center py-12"
        >
          <Bot className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
          <h3 className="text-lg font-semibold mb-2">No agents found</h3>
          <p className="text-muted-foreground mb-4">
            Try adjusting your search or filters
          </p>
        </motion.div>
      )}

      {/* Info Banner */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.5 }}
      >
        <Card className="border-blue-500/20 bg-blue-500/5">
          <CardContent className="pt-6">
            <p className="text-sm text-muted-foreground">
              💡 <strong>Note:</strong> This is a demo UI showing sample agents. In the production version,
              you'll be able to create custom agents, configure their prompts, and assign models.
              Agent creation and editing features will be enabled in Level 3.
            </p>
          </CardContent>
        </Card>
      </motion.div>
    </div>
  );
}
