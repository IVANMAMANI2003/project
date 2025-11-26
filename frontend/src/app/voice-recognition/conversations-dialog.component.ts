import { CommonModule } from '@angular/common';
import { Component, Inject, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatChipsModule } from '@angular/material/chips';
import { MatNativeDateModule } from '@angular/material/core';
import { MatDatepickerModule } from '@angular/material/datepicker';
import { MAT_DIALOG_DATA, MatDialogModule, MatDialogRef } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSelectModule } from '@angular/material/select';
import { MatTableModule } from '@angular/material/table';
import { VoiceRecognitionService } from '../services/voice-recognition.service';

interface Conversation {
  id: string;
  studentId?: string;
  studentName?: string;
  totalTurns: number;
  summary?: string;
  createdAt: string;
  updatedAt?: string;
  turns?: ConversationTurn[];
}

interface ConversationTurn {
  turnNumber: number;
  userText: string;
  userEmotion: string;
  emotionConfidence: number;
  textSentiment?: string;
  textSentimentScore?: number;
  textEmotion?: string;
  botQuestion: string;
  createdAt: string;
}

@Component({
  selector: 'app-conversations-dialog',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    MatDialogModule,
    MatButtonModule,
    MatCardModule,
    MatIconModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    MatDatepickerModule,
    MatNativeDateModule,
    MatTableModule,
    MatPaginatorModule,
    MatChipsModule,
    MatProgressSpinnerModule
  ],
  template: `
    <div class="conversations-dialog">
      <h2 mat-dialog-title>
        <mat-icon>history</mat-icon>
        Conversaciones Anteriores
      </h2>

      <mat-dialog-content>
        <!-- Filtros -->
        <div class="filters-section">
          <mat-form-field appearance="outline">
            <mat-label>Buscar por texto</mat-label>
            <input matInput [(ngModel)]="searchText" (input)="applyFilters()" placeholder="Buscar en conversaciones...">
            <mat-icon matPrefix>search</mat-icon>
          </mat-form-field>

          <mat-form-field appearance="outline">
            <mat-label>Filtrar por emoción</mat-label>
            <mat-select [(ngModel)]="selectedEmotion" (selectionChange)="applyFilters()">
              <mat-option value="">Todas</mat-option>
              <mat-option value="happy">Alegre</mat-option>
              <mat-option value="sad">Triste</mat-option>
              <mat-option value="angry">Enojado</mat-option>
              <mat-option value="neutral">Neutral</mat-option>
              <mat-option value="fear">Temeroso</mat-option>
              <mat-option value="surprise">Sorprendido</mat-option>
              <mat-option value="disgust">Disgustado</mat-option>
            </mat-select>
          </mat-form-field>

          <mat-form-field appearance="outline">
            <mat-label>Filtrar por sentimiento</mat-label>
            <mat-select [(ngModel)]="selectedSentiment" (selectionChange)="applyFilters()">
              <mat-option value="">Todos</mat-option>
              <mat-option value="positive">Positivo</mat-option>
              <mat-option value="negative">Negativo</mat-option>
              <mat-option value="neutral">Neutro</mat-option>
            </mat-select>
          </mat-form-field>

          <mat-form-field appearance="outline">
            <mat-label>Ordenar por</mat-label>
            <mat-select [(ngModel)]="sortBy" (selectionChange)="applyFilters()">
              <mat-option value="date">Fecha (más reciente)</mat-option>
              <mat-option value="turns">Número de turnos</mat-option>
            </mat-select>
          </mat-form-field>

          <button mat-raised-button color="warn" (click)="clearFilters()">
            <mat-icon>clear</mat-icon>
            Limpiar Filtros
          </button>
        </div>

        <!-- Lista de conversaciones -->
        <div class="conversations-list" *ngIf="!isLoading">
          <div *ngIf="conversations.length === 0" class="empty-state">
            <mat-icon>inbox</mat-icon>
            <p>No hay conversaciones guardadas</p>
            <p class="empty-hint">Las conversaciones se guardan automáticamente después de cada sesión</p>
          </div>

          <div *ngIf="conversations.length > 0 && filteredConversations.length === 0" class="empty-state">
            <mat-icon>filter_alt</mat-icon>
            <p>No se encontraron conversaciones con los filtros aplicados</p>
            <button mat-raised-button color="primary" (click)="clearFilters()">
              Limpiar Filtros
            </button>
          </div>

          <mat-card *ngFor="let conversation of paginatedConversations" 
                    class="conversation-card"
                    [class.selected]="selectedConversationId === conversation.id"
                    (click)="selectConversation(conversation)">
            <mat-card-header>
              <mat-card-title>
                Conversación #{{ conversation.id.substring(0, 8) }}
                <span class="turn-badge">{{ conversation.totalTurns }} turnos</span>
              </mat-card-title>
              <mat-card-subtitle>
                <mat-icon>schedule</mat-icon>
                <span>{{ formatDate(conversation.createdAt) }}</span>
                <span *ngIf="conversation.studentName" class="student-name">
                  • {{ conversation.studentName }}
                </span>
              </mat-card-subtitle>
            </mat-card-header>

            <mat-card-content>
              <div class="conversation-preview" *ngIf="conversation.turns && conversation.turns.length > 0">
                <div class="preview-turn" *ngFor="let turn of conversation.turns.slice(0, 2)">
                  <div class="preview-user">
                    <strong>Usuario:</strong> "{{ turn.userText.substring(0, 50) }}{{ turn.userText.length > 50 ? '...' : '' }}"
                    <mat-chip [class]="'emotion-' + turn.userEmotion" class="chip-small">
                      🎤 {{ turn.userEmotion }}
                    </mat-chip>
                    <mat-chip *ngIf="turn.textSentiment" [class]="'sentiment-' + turn.textSentiment" class="chip-small">
                      📝 {{ turn.textSentiment }}
                    </mat-chip>
                  </div>
                  <div class="preview-bot">
                    <strong>Bot:</strong> "{{ turn.botQuestion.substring(0, 50) }}{{ turn.botQuestion.length > 50 ? '...' : '' }}"
                  </div>
                </div>
                <div *ngIf="conversation.turns.length > 2" class="more-turns">
                  +{{ conversation.turns.length - 2 }} turnos más...
                </div>
              </div>
            </mat-card-content>

            <mat-card-actions>
              <button mat-button color="primary" (click)="viewConversation(conversation, $event)">
                <mat-icon>visibility</mat-icon>
                Ver Detalles
              </button>
              <button mat-button color="accent" (click)="loadConversation(conversation, $event)">
                <mat-icon>download</mat-icon>
                Cargar
              </button>
            </mat-card-actions>
          </mat-card>

          <!-- Paginación -->
          <mat-paginator 
            *ngIf="filteredConversations.length > 0"
            [length]="filteredConversations.length"
            [pageSize]="pageSize"
            [pageIndex]="pageIndex"
            [pageSizeOptions]="[5, 10, 20, 50]"
            (page)="onPageChange($event)"
            showFirstLastButtons>
          </mat-paginator>
        </div>

        <!-- Loading -->
        <div class="loading" *ngIf="isLoading">
          <mat-spinner></mat-spinner>
          <p>Cargando conversaciones...</p>
        </div>
      </mat-dialog-content>

      <mat-dialog-actions>
        <button mat-button (click)="close()">Cerrar</button>
      </mat-dialog-actions>
    </div>
  `,
  styles: [`
    .conversations-dialog {
      min-height: 500px;
    }

    h2[mat-dialog-title] {
      display: flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 20px;
    }

    .filters-section {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 15px;
      margin-bottom: 20px;
      padding: 20px;
      background: #f5f5f5;
      border-radius: 8px;
    }

    .filters-section mat-form-field {
      width: 100%;
    }

    .conversations-list {
      max-height: 60vh;
      overflow-y: auto;
    }

    .conversation-card {
      margin-bottom: 15px;
      cursor: pointer;
      transition: all 0.3s ease;
    }

    .conversation-card:hover {
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
      transform: translateY(-2px);
    }

    .conversation-card.selected {
      border: 2px solid #1976d2;
      background: #e3f2fd;
    }

    .turn-badge {
      background: #1976d2;
      color: white;
      padding: 4px 8px;
      border-radius: 12px;
      font-size: 12px;
      margin-left: 10px;
    }

    .student-name {
      color: #666;
      margin-left: 5px;
    }

    .conversation-preview {
      margin-top: 10px;
    }

    .preview-turn {
      margin-bottom: 10px;
      padding: 10px;
      background: #fafafa;
      border-radius: 4px;
    }

    .preview-user, .preview-bot {
      margin: 5px 0;
      font-size: 13px;
    }

    .preview-user strong, .preview-bot strong {
      color: #1976d2;
    }

    .chip-small {
      font-size: 10px !important;
      height: 20px !important;
      padding: 0 6px !important;
      margin-left: 5px;
    }

    .more-turns {
      text-align: center;
      color: #666;
      font-style: italic;
      margin-top: 10px;
    }

    .empty-state {
      text-align: center;
      padding: 60px 20px;
      color: #9e9e9e;
    }

    .empty-state mat-icon {
      font-size: 64px;
      width: 64px;
      height: 64px;
      margin-bottom: 20px;
    }

    .empty-hint {
      font-size: 14px;
      color: #999;
      margin-top: 10px;
    }

    .loading {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 60px 20px;
      gap: 20px;
    }

    .emotion-happy {
      background-color: #4caf50 !important;
      color: white !important;
    }

    .emotion-sad {
      background-color: #2196f3 !important;
      color: white !important;
    }

    .emotion-angry {
      background-color: #f44336 !important;
      color: white !important;
    }

    .emotion-neutral {
      background-color: #9e9e9e !important;
      color: white !important;
    }

    .sentiment-positive {
      background-color: #4caf50 !important;
      color: white !important;
    }

    .sentiment-negative {
      background-color: #f44336 !important;
      color: white !important;
    }

    .sentiment-neutral {
      background-color: #9e9e9e !important;
      color: white !important;
    }
  `]
})
export class ConversationsDialogComponent implements OnInit {
  conversations: Conversation[] = [];
  filteredConversations: Conversation[] = [];
  paginatedConversations: Conversation[] = [];
  isLoading = false;
  searchText = '';
  selectedEmotion = '';
  selectedSentiment = '';
  sortBy = 'date';
  selectedConversationId: string | null = null;
  pageSize = 10;
  pageIndex = 0;

  constructor(
    public dialogRef: MatDialogRef<ConversationsDialogComponent>,
    @Inject(MAT_DIALOG_DATA) public data: any,
    private voiceService: VoiceRecognitionService
  ) {}

  ngOnInit(): void {
    this.loadConversations();
  }

  loadConversations(): void {
    this.isLoading = true;
    console.log('Cargando conversaciones desde:', 'http://localhost:8080/api/conversations');
    
    this.voiceService.getConversations().subscribe({
      next: (conversations) => {
        console.log('✅ Conversaciones recibidas del backend:', conversations);
        console.log('📊 Número de conversaciones:', conversations?.length || 0);
        
        if (!conversations || conversations.length === 0) {
          console.warn('⚠️ No se recibieron conversaciones del backend');
        }
        
        this.conversations = conversations || [];
        
        // Verificar si hay turnos
        this.conversations.forEach(conv => {
          console.log(`  Conversación ${conv.id?.substring(0, 8)}: ${conv.turns?.length || 0} turnos, Total: ${conv.totalTurns}`);
        });
        
        this.applyFilters();
        this.isLoading = false;
      },
      error: (error) => {
        console.error('❌ Error cargando conversaciones:', error);
        console.error('Status:', error.status);
        console.error('Status Text:', error.statusText);
        console.error('URL:', error.url);
        console.error('Error completo:', error);
        if (error.error) {
          console.error('Detalles del error:', error.error);
        }
        this.isLoading = false;
      }
    });
  }

  applyFilters(): void {
    let filtered = [...this.conversations];

    // Filtro por texto
    if (this.searchText) {
      const searchLower = this.searchText.toLowerCase();
      filtered = filtered.filter(conv => {
        const hasText = conv.turns?.some(turn => 
          turn.userText.toLowerCase().includes(searchLower) ||
          turn.botQuestion.toLowerCase().includes(searchLower)
        );
        return hasText || conv.summary?.toLowerCase().includes(searchLower);
      });
    }

    // Filtro por emoción
    if (this.selectedEmotion) {
      filtered = filtered.filter(conv => 
        conv.turns?.some(turn => turn.userEmotion === this.selectedEmotion)
      );
    }

    // Filtro por sentimiento
    if (this.selectedSentiment) {
      filtered = filtered.filter(conv => 
        conv.turns?.some(turn => turn.textSentiment === this.selectedSentiment)
      );
    }

    // Ordenar
    if (this.sortBy === 'date') {
      filtered.sort((a, b) => 
        new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime()
      );
    } else if (this.sortBy === 'turns') {
      filtered.sort((a, b) => b.totalTurns - a.totalTurns);
    }

    this.filteredConversations = filtered;
    this.pageIndex = 0;
    this.updatePaginatedConversations();
  }

  clearFilters(): void {
    this.searchText = '';
    this.selectedEmotion = '';
    this.selectedSentiment = '';
    this.sortBy = 'date';
    this.applyFilters();
  }

  updatePaginatedConversations(): void {
    const start = this.pageIndex * this.pageSize;
    const end = start + this.pageSize;
    this.paginatedConversations = this.filteredConversations.slice(start, end);
  }

  onPageChange(event: PageEvent): void {
    this.pageIndex = event.pageIndex;
    this.pageSize = event.pageSize;
    this.updatePaginatedConversations();
  }

  selectConversation(conversation: Conversation): void {
    this.selectedConversationId = conversation.id;
  }

  viewConversation(conversation: Conversation, event: Event): void {
    event.stopPropagation();
    // Aquí podrías abrir otro diálogo con los detalles completos
    console.log('Ver conversación:', conversation);
  }

  loadConversation(conversation: Conversation, event: Event): void {
    event.stopPropagation();
    this.dialogRef.close({ conversation });
  }

  formatDate(dateString: string): string {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleDateString('es-ES', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  }

  close(): void {
    this.dialogRef.close();
  }
}

