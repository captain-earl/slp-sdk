import axios, { AxiosInstance } from 'axios';

export interface GHLConfig {
  apiKey: string;
  locationId: string;
  baseUrl?: string;
}

export interface GHLContact {
  id: string;
  email?: string;
  phone?: string;
  firstName?: string;
  lastName?: string;
  tags?: string[];
  customFields?: Record<string, unknown>;
}

export class GHLClient {
  private http: AxiosInstance;
  private locationId: string;

  contacts: ContactsAPI;
  opportunities: OpportunitiesAPI;
  campaigns: CampaignsAPI;

  constructor(config: GHLConfig) {
    this.locationId = config.locationId;
    
    this.http = axios.create({
      baseURL: config.baseUrl || 'https://rest.gohighlevel.com/v1',
      headers: {
        'Authorization': `Bearer ${config.apiKey}`,
        'Content-Type': 'application/json',
      },
    });

    this.contacts = new ContactsAPI(this.http, this.locationId);
    this.opportunities = new OpportunitiesAPI(this.http, this.locationId);
    this.campaigns = new CampaignsAPI(this.http, this.locationId);
  }

  async connect(): Promise<void> {
    // Verify by fetching location
    await this.http.get(`/locations/${this.locationId}`);
  }

  async health(): Promise<boolean> {
    try {
      await this.http.get(`/locations/${this.locationId}`, { timeout: 5000 });
      return true;
    } catch {
      return false;
    }
  }
}

class ContactsAPI {
  constructor(private http: AxiosInstance, private locationId: string) {}

  async list(query?: { limit?: number; page?: number }): Promise<GHLContact[]> {
    const response = await this.http.get('/contacts', {
      params: { locationId: this.locationId, ...query },
    });
    return response.data?.contacts || [];
  }

  async get(id: string): Promise<GHLContact> {
    const response = await this.http.get(`/contacts/${id}`);
    return response.data;
  }

  async create(data: Partial<GHLContact>): Promise<GHLContact> {
    const response = await this.http.post('/contacts', {
      locationId: this.locationId,
      ...data,
    });
    return response.data;
  }

  async update(id: string, data: Partial<GHLContact>): Promise<GHLContact> {
    const response = await this.http.put(`/contacts/${id}`, data);
    return response.data;
  }

  async search(query: string): Promise<GHLContact[]> {
    const response = await this.http.get('/contacts/search', {
      params: { locationId: this.locationId, query },
    });
    return response.data?.contacts || [];
  }
}

class OpportunitiesAPI {
  constructor(private http: AxiosInstance, private locationId: string) {}

  async list(pipelineId?: string): Promise<unknown[]> {
    const params: Record<string, string> = { locationId: this.locationId };
    if (pipelineId) params.pipelineId = pipelineId;
    
    const response = await this.http.get('/opportunities', { params });
    return response.data?.opportunities || [];
  }

  async create(data: Record<string, unknown>): Promise<unknown> {
    const response = await this.http.post('/opportunities', {
      locationId: this.locationId,
      ...data,
    });
    return response.data;
  }
}

class CampaignsAPI {
  constructor(private http: AxiosInstance, private locationId: string) {}

  async list(): Promise<unknown[]> {
    const response = await this.http.get('/campaigns', {
      params: { locationId: this.locationId },
    });
    return response.data?.campaigns || [];
  }
}
