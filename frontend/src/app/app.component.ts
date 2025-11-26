import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatListModule } from '@angular/material/list';
import { MatSidenavModule } from '@angular/material/sidenav';
import { MatToolbarModule } from '@angular/material/toolbar';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [
    CommonModule,
    RouterOutlet,
    RouterLink,
    RouterLinkActive,
    MatToolbarModule,
    MatButtonModule,
    MatIconModule,
    MatSidenavModule,
    MatListModule
  ],
  template: `
    <mat-sidenav-container class="sidenav-container">
      <mat-sidenav #drawer class="sidenav" fixedInViewport
          [attr.role]="'navigation'"
          [mode]="'over'"
          [opened]="false">
        <mat-toolbar>Menú</mat-toolbar>
        <mat-nav-list>
          <a mat-list-item [routerLink]="['/dashboard']" routerLinkActive="active">
            <mat-icon>dashboard</mat-icon>
            <span>Dashboard</span>
          </a>
          <a mat-list-item [routerLink]="['/students']" routerLinkActive="active">
            <mat-icon>people</mat-icon>
            <span>Estudiantes</span>
          </a>
          <a mat-list-item [routerLink]="['/student-registration']" routerLinkActive="active">
            <mat-icon>person_add</mat-icon>
            <span>Registrar Estudiante</span>
          </a>
          <a mat-list-item [routerLink]="['/attendance']" routerLinkActive="active">
            <mat-icon>event_available</mat-icon>
            <span>Asistencias</span>
          </a>
          <a mat-list-item [routerLink]="['/facial-attendance']" routerLinkActive="active">
            <mat-icon>face</mat-icon>
            <span>Asistencia Facial</span>
          </a>
          <a mat-list-item [routerLink]="['/voice-recognition']" routerLinkActive="active">
            <mat-icon>mic</mat-icon>
            <span>Reconocimiento de Voz</span>
          </a>
          <a mat-list-item [routerLink]="['/cnn-emotion-analysis']" routerLinkActive="active">
            <mat-icon>psychology</mat-icon>
            <span>CNN-VGG16 Emociones</span>
          </a>
          <a mat-list-item [routerLink]="['/facial-emotion-recognition']" routerLinkActive="active">
            <mat-icon>sentiment_satisfied</mat-icon>
            <span>Rec. Emociones Faciales</span>
          </a>
          <a mat-list-item [routerLink]="['/cnn-face']" routerLinkActive="active">
            <mat-icon>psychology</mat-icon>
            <span>CNN Face</span>
          </a>
          <a mat-list-item [routerLink]="['/reports']" routerLinkActive="active">
            <mat-icon>assessment</mat-icon>
            <span>Reportes</span>
          </a>
        </mat-nav-list>
      </mat-sidenav>
      
      <mat-sidenav-content>
        <mat-toolbar color="primary">
          <button
            type="button"
            aria-label="Toggle sidenav"
            mat-icon-button
            (click)="drawer.toggle()">
            <mat-icon aria-label="Side nav toggle icon">menu</mat-icon>
          </button>
          <span>Sistema de Asistencia UPeU</span>
          <span class="spacer"></span>
          <button mat-icon-button>
            <mat-icon>account_circle</mat-icon>
          </button>
        </mat-toolbar>
        
        <main class="content">
          <router-outlet></router-outlet>
        </main>
      </mat-sidenav-content>
    </mat-sidenav-container>
  `,
  styles: [`
    .sidenav-container {
      height: 100vh;
    }
    
    .sidenav {
      width: 200px;
    }
    
    .sidenav .mat-toolbar {
      background: inherit;
    }
    
    .mat-toolbar.mat-primary {
      position: sticky;
      top: 0;
      z-index: 1;
    }
    
    .spacer {
      flex: 1 1 auto;
    }
    
    .content {
      padding: 20px;
    }
    
    a {
      text-decoration: none;
      color: inherit;
      display: flex;
      align-items: center;
      width: 100%;
      padding: 0;
    }
    
    a:hover {
      background-color: rgba(0,0,0,0.04);
    }
    
    mat-nav-list a {
      cursor: pointer;
    }
    
    mat-nav-list mat-icon {
      margin-right: 10px;
    }
    
    mat-nav-list a.active {
      background-color: rgba(25, 118, 210, 0.1);
      color: #1976d2;
    }
    
    mat-nav-list a span {
      flex: 1;
    }
  `]
})
export class AppComponent {
  title = 'Sistema de Asistencia UPeU';
}
