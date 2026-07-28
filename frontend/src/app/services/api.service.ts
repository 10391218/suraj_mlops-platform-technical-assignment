import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private readonly BASE_URL = 'http://localhost:8000/api/v1';

  constructor(private http: HttpClient) {}

  getModels(skip: number = 0, limit: number = 100): Observable<any[]> {
    let params = new HttpParams()
      .set('skip', skip.toString())
      .set('limit', limit.toString());
    return this.http.get<any[]>(`${this.BASE_URL}/models`, { params });
  }

  getModel(modelId: string): Observable<any> {
    return this.http.get<any>(`${this.BASE_URL}/models/${modelId}`);
  }

  createModel(modelData: any): Observable<any> {
    return this.http.post<any>(`${this.BASE_URL}/models`, modelData);
  }

  createVersion(modelId: string, versionData: any): Observable<any> {
    return this.http.post<any>(`${this.BASE_URL}/models/${modelId}/versions`, versionData);
  }

  getVersions(modelId: string): Observable<any[]> {
    return this.http.get<any[]>(`${this.BASE_URL}/models/${modelId}/versions`);
  }

  approveVersion(modelId: string, versionId: string, approveData: any): Observable<any> {
    return this.http.post<any>(
      `${this.BASE_URL}/models/${modelId}/versions/${versionId}/approve`,
      approveData
    );
  }

  updateVersionStage(modelId: string, versionId: string, updateData: any): Observable<any> {
    return this.http.patch<any>(
      `${this.BASE_URL}/models/${modelId}/versions/${versionId}`,
      updateData
    );
  }

  getDeployments(modelId?: string, environment?: string, skip: number = 0, limit: number = 100): Observable<any[]> {
    let params = new HttpParams()
      .set('skip', skip.toString())
      .set('limit', limit.toString());
    
    if (modelId) {
      params = params.set('model_id', modelId);
    }
    if (environment) {
      params = params.set('environment', environment);
    }
    
    return this.http.get<any[]>(`${this.BASE_URL}/deployments`, { params });
  }

  getDeployment(deploymentId: string): Observable<any> {
    return this.http.get<any>(`${this.BASE_URL}/deployments/${deploymentId}`);
  }

  createDeployment(deploymentData: any): Observable<any> {
    return this.http.post<any>(`${this.BASE_URL}/deployments`, deploymentData);
  }

  retryDeployment(deploymentId: string, retryData: any = {}): Observable<any> {
    return this.http.post<any>(`${this.BASE_URL}/deployments/${deploymentId}/retry`, retryData);
  }

  rollbackDeployment(deploymentId: string, rollbackData: any = {}): Observable<any> {
    return this.http.post<any>(`${this.BASE_URL}/deployments/${deploymentId}/rollback`, rollbackData);
  }

  simulateDeployment(deploymentId: string, shouldFail: boolean = false): Observable<any> {
    let params = new HttpParams().set('should_fail', shouldFail.toString());
    return this.http.post<any>(`${this.BASE_URL}/deployments/${deploymentId}/simulate`, {}, { params });
  }

  getMetrics(modelId: string, versionId: string, environment: string = 'production'): Observable<any> {
    let params = new HttpParams().set('environment', environment);
    return this.http.get<any>(`${this.BASE_URL}/deployments/metrics/${modelId}/${versionId}`, { params });
  }
}
