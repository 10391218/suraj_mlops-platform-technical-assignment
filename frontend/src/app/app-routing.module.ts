import { NgModule } from '@angular/core';
import { RouterModule, Routes } from '@angular/router';
import { ModelListComponent } from './models/model-list/model-list.component';
import { ModelDetailComponent } from './models/model-detail/model-detail.component';
import { CreateModelComponent } from './models/create-model/create-model.component';
import { DeploymentListComponent } from './deployments/deployment-list/deployment-list.component';
import { DeploymentFormComponent } from './deployments/deployment-form/deployment-form.component';
import { DeploymentDetailComponent } from './deployments/deployment-detail/deployment-detail.component';
import { MonitoringDashboardComponent } from './monitoring/monitoring-dashboard/monitoring-dashboard.component';

const routes: Routes = [
  { path: '', redirectTo: '/models', pathMatch: 'full' },
  { path: 'models', component: ModelListComponent },
  { path: 'models/create', component: CreateModelComponent },
  { path: 'models/:id', component: ModelDetailComponent },
  { path: 'deployments', component: DeploymentListComponent },
  { path: 'deployments/create', component: DeploymentFormComponent },
  { path: 'deployments/:id', component: DeploymentDetailComponent },
  { path: 'monitoring', component: MonitoringDashboardComponent }
];

@NgModule({
  imports: [RouterModule.forRoot(routes)],
  exports: [RouterModule]
})
export class AppRoutingModule { }
