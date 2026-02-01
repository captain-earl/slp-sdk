import axios, { AxiosInstance } from 'axios';
import { ComposioClient } from './integrations/composio.js';
import { GHLClient } from './integrations/ghl.js';
import { SuperMemoryClient } from './integrations/supermemory.js';

export interface SLPConfig {
  apiKey: string;
  endpoint?: string;
  composioApiKey?: string;
  ghlApiKey?: string;
  ghlLocationId?: string;
  supermemoryApiKey?: string;
}

export class SLPClient {
  private http: AxiosInstance;
  private config: SLPConfig;
  private connected = false;

  composio: ComposioClient;
  ghl: GHLClient;
  memory: SuperMemoryClient;

  constructor(config: SLPConfig) {
    this.config = config;
    
    this.http = axios.create({
      baseURL: config.endpoint || 'https://api.servicelinepro.com',
      headers: {
        'Authorization': `Bearer ${config.apiKey}`,
        'Content-Type': 'application/json',
      },
    });

    // Initialize sub-clients
    this.composio = new ComposioClient({
      apiKey: config.composioApiKey || process.env.COMPOSIO_API_KEY || '',
    });

    this.ghl = new GHLClient({
      apiKey: config.ghlApiKey || process.env.GHL_API_KEY || '',
      locationId: config.ghlLocationId || process.env.GHL_LOCATION_ID || '',
    });

    this.memory = new SuperMemoryClient({
      apiKey: config.supermemoryApiKey || process.env.SUPERMEMORY_API_KEY || '',
    });
  }

  async connect(): Promise<void> {
    // Initialize all integrations
    await Promise.all([
      this.composio.connect(),
      this.ghl.connect(),
      this.memory.connect(),
    ]);
    
    this.connected = true;
  }

  async disconnect(): Promise<void> {
    this.connected = false;
  }

  async isConnected(): Promise<boolean> {
    return this.connected;
  }

  async health(): Promise<Record<string, boolean>> {
    return {
      composio: await this.composio.health(),
      ghl: await this.ghl.health(),
      memory: await this.memory.health(),
    };
  }
}
