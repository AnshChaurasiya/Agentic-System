/**
 * New Model Page - Register a new AI model
 * 
 * Form to add:
 * - Local GGUF models
 * - Cloud provider models (OpenAI, Anthropic, etc.)
 */

'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useModelStore } from '@/store/modelStore';
import { MODEL_TYPE_LABELS, ModelType, QUANTIZATION_LEVELS } from '@/types/model';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { useToast } from '@/hooks/use-toast';

export default function NewModelPage() {
  const router = useRouter();
  const { createModel, isLoading } = useModelStore();
  const { toast } = useToast();

  const [formData, setFormData] = useState({
    name: '',
    model_type: 'local' as ModelType,
    model_path: '',
    model_size: '',
    quantization: '',
    context_window: '',
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    try {
      await createModel({
        name: formData.name,
        model_type: formData.model_type,
        model_path: formData.model_path,
        model_size: formData.model_size ? parseInt(formData.model_size) : null,
        quantization: formData.quantization || null,
        context_window: formData.context_window ? parseInt(formData.context_window) : null,
        parameters: null,
      });

      toast({
        title: 'Success',
        description: `Model "${formData.name}" created`,
      });

      router.push('/dashboard/models');
    } catch (error) {
      // Error already shown via store
    }
  };

  const isLocal = formData.model_type === 'local';

  return (
    <div className="container mx-auto px-4 py-8 max-w-2xl">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Add New Model</h1>
        <p className="text-muted-foreground">
          Register a local GGUF model or cloud provider model
        </p>
      </div>

      {/* Form */}
      <Card className="p-6">
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Model Name */}
          <div>
            <Label htmlFor="name">Model Name *</Label>
            <Input
              id="name"
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              placeholder="e.g., Llama-3-8B-Q4"
              required
            />
            <p className="text-xs text-muted-foreground mt-1">
              Unique name for this model
            </p>
          </div>

          {/* Model Type */}
          <div>
            <Label htmlFor="model_type">Model Type *</Label>
            <select
              id="model_type"
              value={formData.model_type}
              onChange={(e) =>
                setFormData({ ...formData, model_type: e.target.value as ModelType })
              }
              className="w-full px-3 py-2 border rounded-md"
              required
            >
              {Object.entries(MODEL_TYPE_LABELS).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </div>

          {/* Model Path */}
          <div>
            <Label htmlFor="model_path">
              {isLocal ? 'File Path *' : 'Model Identifier *'}
            </Label>
            <Input
              id="model_path"
              type="text"
              value={formData.model_path}
              onChange={(e) => setFormData({ ...formData, model_path: e.target.value })}
              placeholder={
                isLocal
                  ? 'e.g., /models/llama-3-8b-Q4_K_M.gguf'
                  : 'e.g., gpt-4, claude-3-opus'
              }
              required
            />
            <p className="text-xs text-muted-foreground mt-1">
              {isLocal
                ? 'Absolute path to GGUF file'
                : 'Model identifier from provider'}
            </p>
          </div>

          {/* Model Size (Local only) */}
          {isLocal && (
            <div>
              <Label htmlFor="model_size">Model Size (bytes)</Label>
              <Input
                id="model_size"
                type="number"
                value={formData.model_size}
                onChange={(e) => setFormData({ ...formData, model_size: e.target.value })}
                placeholder="e.g., 4368709120 (4GB)"
              />
              <p className="text-xs text-muted-foreground mt-1">
                File size in bytes
              </p>
            </div>
          )}

          {/* Quantization (Local only) */}
          {isLocal && (
            <div>
              <Label htmlFor="quantization">Quantization</Label>
              <select
                id="quantization"
                value={formData.quantization}
                onChange={(e) => setFormData({ ...formData, quantization: e.target.value })}
                className="w-full px-3 py-2 border rounded-md"
              >
                <option value="">Select quantization</option>
                {QUANTIZATION_LEVELS.map((level) => (
                  <option key={level} value={level}>
                    {level}
                  </option>
                ))}
              </select>
              <p className="text-xs text-muted-foreground mt-1">
                Quantization level of GGUF file
              </p>
            </div>
          )}

          {/* Context Window */}
          <div>
            <Label htmlFor="context_window">Context Window (tokens)</Label>
            <Input
              id="context_window"
              type="number"
              value={formData.context_window}
              onChange={(e) => setFormData({ ...formData, context_window: e.target.value })}
              placeholder="e.g., 4096, 8192, 32768"
            />
            <p className="text-xs text-muted-foreground mt-1">
              Maximum context length in tokens
            </p>
          </div>

          {/* Actions */}
          <div className="flex gap-3 pt-4">
            <Button type="submit" disabled={isLoading} className="flex-1">
              {isLoading ? 'Creating...' : 'Create Model'}
            </Button>
            <Button
              type="button"
              variant="outline"
              onClick={() => router.back()}
              disabled={isLoading}
            >
              Cancel
            </Button>
          </div>
        </form>
      </Card>

      {/* Info Card */}
      <Card className="p-6 mt-6 bg-muted">
        <h3 className="font-semibold mb-2">💡 Tips</h3>
        <ul className="text-sm space-y-1 text-muted-foreground">
          <li>• For local models, ensure the GGUF file exists at the specified path</li>
          <li>• For cloud models, add provider tokens in Settings first</li>
          <li>• Model names must be unique within your account</li>
          <li>• Use quantized models (Q4_K_M, Q5_K_M) for better performance</li>
        </ul>
      </Card>
    </div>
  );
}
