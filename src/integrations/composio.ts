import axios, { AxiosInstance } from 'axios';

export interface ComposioConfig {
  apiKey: string;
  baseUrl?: string;
}

export interface ComposioAction {
  name: string;
  description: string;
  parameters: Record<string, unknown>;
}

export class ComposioClient {
  private http: AxiosInstance;
  private connected = false;

  constructor(config: ComposioConfig) {
    this.http = axios.create({
      baseURL: config.baseUrl || 'https://backend.composio.dev/api/v1',
      headers: {
        'x-api-key': config.apiKey,
        'Content-Type': 'application/json',
      },
    });
  }

  async connect(): Promise<void> {
    // Verify connection by fetching actions
    try {
      await this.http.get('/actions');
      this.connected = true;
    } catch (err) {
      throw new Error(`Composio connection failed: ${err}`);
    }
  }

  async health(): Promise<boolean> {
    try {
      await this.http.get('/actions', { timeout: 5000 });
      return true;
    } catch {
      return false;
    }
  }

  async getActions(filter?: { app?: string }): Promise<ComposioAction[]> {
    const params = filter?.app ? { app: filter.app } : {};
    const response = await this.http.get('/actions', { params });
    return response.data?.items || [];
  }

  async execute(actionName: string, params: Record<string, unknown>): Promise<unknown> {
    const response = await this.http.post(`/actions/${actionName}/execute`, {
      params,
    });
    return response.data;
  }

  async executeWithConnection(
    actionName: string,
    connectionId: string,
    params: Record<string, unknown>
  ): Promise<unknown> {
    const response = await this.http.post(`/actions/${actionName}/execute`, {
      connectionId,
      params,
    });
    return response.data;
  }
}
