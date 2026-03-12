/**
 * Provider Settings Page
 * 
 * Manage API tokens for cloud AI providers.
 */

'use client';

import { useEffect, useState } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useToast } from '@/hooks/use-toast';
import { useProviderStore } from '@/store/providerStore';
import { maskApiToken, PROVIDER_DOCS, PROVIDER_ICONS } from '@/types/provider';
import type { ProviderTokenCreate, ProviderType } from '@/types/provider';

const AVAILABLE_PROVIDERS: { value: ProviderType; label: string; description: string }[] = [
  { value: 'openai', label: 'OpenAI', description: 'GPT-4, GPT-3.5-turbo, and other OpenAI models' },
  { value: 'anthropic', label: 'Anthropic', description: 'Claude 3 Opus, Sonnet, and Haiku models' },
  { value: 'huggingface', label: 'Hugging Face', description: 'Access thousands of open-source models' },
  { value: 'openrouter', label: 'OpenRouter', description: 'Unified API for multiple providers' },
  { value: 'cohere', label: 'Cohere', description: 'Command and embedding models' },
  { value: 'replicate', label: 'Replicate', description: 'Run open-source models in the cloud' },
  { value: 'custom', label: 'Custom Provider', description: 'Your own API endpoint' },
];

export default function ProvidersPage() {
  const { toast } = useToast();
  const { providers, isLoading, error, fetchProviders, createProvider, deleteProvider } = useProviderStore();
  const [isAddingProvider, setIsAddingProvider] = useState(false);
  const [selectedProvider, setSelectedProvider] = useState<ProviderType>('openai');
  const [apiToken, setApiToken] = useState('');

  useEffect(() => {
    fetchProviders();
  }, [fetchProviders]);

  const handleAddProvider = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!apiToken || apiToken.length < 10) {
      toast({
        variant: 'destructive',
        title: 'Invalid Token',
        description: 'API token must be at least 10 characters long.',
      });
      return;
    }

    try {
      const data: ProviderTokenCreate = {
        provider_name: selectedProvider,
        api_token: apiToken,
        token_metadata: {},
      };

      await createProvider(data);

      toast({
        title: 'Provider Added',
        description: `${selectedProvider} API token has been saved successfully.`,
      });

      // Reset form
      setApiToken('');
      setIsAddingProvider(false);
    } catch (err: any) {
      toast({
        variant: 'destructive',
        title: 'Failed to Add Provider',
        description: err.response?.data?.detail || 'An error occurred while saving the token.',
      });
    }
  };

  const handleDeleteProvider = async (id: number, providerName: string) => {
    if (!confirm(`Are you sure you want to delete the ${providerName} token?`)) {
      return;
    }

    try {
      await deleteProvider(id);
      toast({
        title: 'Provider Deleted',
        description: `${providerName} token has been removed.`,
      });
    } catch (err: any) {
      toast({
        variant: 'destructive',
        title: 'Failed to Delete Provider',
        description: err.response?.data?.detail || 'An error occurred.',
      });
    }
  };

  const availableToAdd = AVAILABLE_PROVIDERS.filter(
    (p) => !providers.find((existing) => existing.provider_name === p.value && existing.is_active)
  );

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Provider Settings</h1>
        <p className="text-muted-foreground mt-2">
          Manage API tokens for cloud AI providers
        </p>
      </div>

      {/* Add Provider Section */}
      {availableToAdd.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Add Provider Token</CardTitle>
            <CardDescription>
              Configure API tokens to use cloud-based AI models
            </CardDescription>
          </CardHeader>
          <CardContent>
            {!isAddingProvider ? (
              <Button onClick={() => setIsAddingProvider(true)}>
                Add Provider Token
              </Button>
            ) : (
              <form onSubmit={handleAddProvider} className="space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="provider">Provider</Label>
                  <select
                    id="provider"
                    value={selectedProvider}
                    onChange={(e) => setSelectedProvider(e.target.value as ProviderType)}
                    className="w-full px-3 py-2 border rounded-md"
                    required
                  >
                    {availableToAdd.map((provider) => (
                      <option key={provider.value} value={provider.value}>
                        {provider.label} - {provider.description}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="api_token">API Token</Label>
                  <Input
                    id="api_token"
                    type="password"
                    value={apiToken}
                    onChange={(e) => setApiToken(e.target.value)}
                    placeholder="Enter your API token"
                    required
                    minLength={10}
                  />
                  <p className="text-sm text-muted-foreground">
                    Your token is encrypted before storage. Get your API key from{' '}
                    <a
                      href={PROVIDER_DOCS[selectedProvider]}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-primary hover:underline"
                    >
                      {selectedProvider} documentation
                    </a>
                  </p>
                </div>

                <div className="flex gap-2">
                  <Button type="submit" disabled={isLoading}>
                    {isLoading ? 'Saving...' : 'Save Token'}
                  </Button>
                  <Button
                    type="button"
                    variant="outline"
                    onClick={() => {
                      setIsAddingProvider(false);
                      setApiToken('');
                    }}
                  >
                    Cancel
                  </Button>
                </div>
              </form>
            )}
          </CardContent>
        </Card>
      )}

      {/* Existing Providers */}
      <div className="space-y-4">
        <h2 className="text-xl font-semibold">Configured Providers</h2>
        {isLoading && providers.length === 0 ? (
          <Card>
            <CardContent className="pt-6">
              <p className="text-center text-muted-foreground">Loading providers...</p>
            </CardContent>
          </Card>
        ) : providers.length === 0 ? (
          <Card>
            <CardContent className="pt-6">
              <p className="text-center text-muted-foreground">
                No providers configured yet. Add a provider token above to get started.
              </p>
            </CardContent>
          </Card>
        ) : (
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {providers.map((provider) => (
              <Card key={provider.id}>
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <CardTitle className="flex items-center gap-2">
                      <span className="text-2xl">{PROVIDER_ICONS[provider.provider_name]}</span>
                      {provider.provider_name.charAt(0).toUpperCase() + provider.provider_name.slice(1)}
                    </CardTitle>
                    {provider.is_active ? (
                      <span className="px-2 py-1 text-xs font-medium bg-green-100 text-green-800 rounded-full">
                        Active
                      </span>
                    ) : (
                      <span className="px-2 py-1 text-xs font-medium bg-gray-100 text-gray-800 rounded-full">
                        Inactive
                      </span>
                    )}
                  </div>
                  <CardDescription>
                    Token: {maskApiToken(provider.encrypted_token || '••••••••')}
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    <p className="text-sm text-muted-foreground">
                      Added: {new Date(provider.created_at).toLocaleDateString()}
                    </p>
                    <div className="flex gap-2">
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => window.open(PROVIDER_DOCS[provider.provider_name], '_blank')}
                      >
                        Documentation
                      </Button>
                      <Button
                        variant="destructive"
                        size="sm"
                        onClick={() => handleDeleteProvider(provider.id, provider.provider_name)}
                      >
                        Remove
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>

      {error && (
        <Card className="border-destructive">
          <CardContent className="pt-6">
            <p className="text-destructive">{error}</p>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
