import { Component, OnInit } from '@angular/core';
import { Router } from '@angular/router';
import { ApiService } from '../../services/api.service';

@Component({
  selector: 'app-model-list',
  templateUrl: './model-list.component.html',
  styleUrls: ['./model-list.component.scss']
})
export class ModelListComponent implements OnInit {
  models: any[] = [];
  loading = false;
  error: string | null = null;
  displayedColumns: string[] = ['id', 'name', 'owner', 'framework', 'versions', 'actions'];

  constructor(private apiService: ApiService, private router: Router) {}

  ngOnInit() {
    this.loadModels();
  }

  loadModels() {
    this.loading = true;
    this.error = null;
    this.apiService.getModels().subscribe({
      next: (data) => {
        this.models = data;
        this.loading = false;
      },
      error: (err) => {
        this.error = 'Failed to load models';
        this.loading = false;
      }
    });
  }

  viewModel(modelId: string) {
    this.router.navigate(['/models', modelId]);
  }

  createModel() {
    this.router.navigate(['/models/create']);
  }
}
