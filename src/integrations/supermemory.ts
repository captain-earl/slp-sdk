import axios, { AxiosInstance } from 'axios';

export interface SuperMemoryConfig {
  apiKey: string;
  baseUrl?: string;
}

export interface MemoryEntry {
  id?: string;
  content: string;
  tags?: string[];
  metadata?: Record<string, unknown>;
  createdAt?: string;
}

export interface SearchResult {
  id: string;
  content: string;
  score: number;
  tags?: string[];
  metadata?: Record<string, unknown>;
}

export class SuperMemoryClient {
  private http: AxiosInstance;

  constructor(config: SuperMemoryConfig) {
    this.http = axios.create({
      baseURL: config.baseUrl || 'https://api.supermemory.ai/v1',
      headers: {
        'Authorization': `Bearer ${config.apiKey}`,
        'Content-Type': 'application/json',
      },
    });
  }

  async connect(): Promise<void> {
    // Verify connection
    await this.http.get('/health');
  }

  async health(): Promise<boolean> {
    try {
      await this.http.get('/health', { timeout: 5000 });
      return true;
    } catch {
      return false;
    }
  }

  async add(entry: MemoryEntry): Promise<{ id: string }> {
    const response = await this.http.post('/memories', entry);
    return response.data;
  }

  async addBulk(entries: MemoryEntry[]): Promise<{ ids: string[] }> {
    const response = await this.http.post('/memories/bulk', { entries });
    return response.data;
  }

  async search(query: string, options?: { limit?: number; tags?: string[] }): Promise<SearchResult[]> {
    const response = await this.http.get('/search', {
      params: { q: query, limit: options?.limit || 10, tags: options?.tags?.join(',') },
    });
    return response.data?.results || [];
  }

  async get(id: string): Promise<MemoryEntry | null> {
    try {
      const response = await this.http.get(`/memories/${id}`);
      return response.data;
    } catch {
      return null;
    }
  }

  async delete(id: string): Promise<void> {
    await this.http.delete(`/memories/${id}`);
  }

  async update(id: string, entry: Partial<MemoryEntry>): Promise<void> {
    await this.http.patch(`/memories/${id}`, entry);
  }

  async list(options?: { limit?: number; tags?: string[] }): Promise<MemoryEntry[]> {
    const response = await this.http.get('/memories', {
      params: { limit: options?.limit || 100, tags: options?.tags?.join(',') },
    });
    return response.data?.memories || [];
  }
}
