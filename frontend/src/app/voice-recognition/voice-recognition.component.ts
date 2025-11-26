import { CommonModule } from '@angular/common';
import { AfterViewInit, Component, ElementRef, OnDestroy, OnInit, ViewChild } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatChipsModule } from '@angular/material/chips';
import { MatNativeDateModule } from '@angular/material/core';
import { MatDatepickerModule } from '@angular/material/datepicker';
import { MatDialog, MatDialogModule } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { MatPaginatorModule } from '@angular/material/paginator';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSelectModule } from '@angular/material/select';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { MatTableModule } from '@angular/material/table';
import { VoiceAnalysisResult, VoiceRecognitionService } from '../services/voice-recognition.service';
import { ConversationsDialogComponent } from './conversations-dialog.component';

interface ConversationTurn {
  turnNumber: number;
  userText: string;
  userEmotion: string;
  emotionConfidence: number;
  botQuestion: string;
  timestamp: Date;
  // Análisis de texto
  textSentiment?: string;
  textSentimentScore?: number;
  textEmotion?: string;
  textEmotionScore?: number;
  textPolarity?: number;
}

@Component({
  selector: 'app-voice-recognition',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    MatButtonModule,
    MatCardModule,
    MatIconModule,
    MatProgressSpinnerModule,
    MatSnackBarModule,
    MatChipsModule,
    MatDialogModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    MatDatepickerModule,
    MatNativeDateModule,
    MatTableModule,
    MatPaginatorModule
  ],
  template: `
    <div class="voice-recognition-container">
      <mat-card>
        <mat-card-header>
          <mat-card-title>
            <mat-icon>mic</mat-icon>
            Reconocimiento de Voz con IA
          </mat-card-title>
          <mat-card-subtitle>
            Habla y el bot analizará tu voz y generará preguntas adaptativas
          </mat-card-subtitle>
        </mat-card-header>

        <mat-card-content>
          <!-- Estado de grabación -->
          <div class="recording-status" *ngIf="isRecording">
            <mat-spinner diameter="40"></mat-spinner>
            <p>🎙️ Grabando... ({{ recordingDuration }}s)</p>
          </div>

          <!-- Controles -->
          <div class="controls">
            <button 
              mat-raised-button 
              color="primary" 
              (click)="startRecording()"
              [disabled]="isRecording || isProcessing">
              <mat-icon>mic</mat-icon>
              {{ isRecording ? 'Grabando...' : 'Iniciar Grabación' }}
            </button>

            <button 
              mat-raised-button 
              color="warn" 
              (click)="stopRecording()"
              [disabled]="!isRecording">
              <mat-icon>stop</mat-icon>
              Detener
            </button>

            <button 
              mat-raised-button 
              (click)="clearConversation()"
              [disabled]="conversationTurns.length === 0">
              <mat-icon>clear</mat-icon>
              Limpiar
            </button>

            <button 
              mat-raised-button 
              color="accent"
              (click)="openConversationsDialog()">
              <mat-icon>history</mat-icon>
              Ver Conversaciones Anteriores
            </button>

            <button 
              mat-raised-button 
              color="primary"
              (click)="saveCurrentConversation()"
              [disabled]="conversationTurns.length === 0 || isSaving">
              <mat-icon>{{ isSaving ? 'hourglass_empty' : 'save' }}</mat-icon>
              {{ isSaving ? 'Guardando...' : 'Guardar Conversación' }}
            </button>
          </div>

          <!-- Procesamiento -->
          <div class="processing" *ngIf="isProcessing">
            <mat-spinner diameter="30"></mat-spinner>
            <p>🔄 Procesando audio...</p>
          </div>

          <!-- Resultados del análisis -->
          <div class="analysis-result" *ngIf="lastAnalysis">
            <h3>📊 Resultados del Análisis</h3>
            <div class="result-item">
              <strong>Texto transcrito:</strong>
              <p>"{{ lastAnalysis.transcription }}"</p>
            </div>
            
            <!-- Análisis de Tono de Voz -->
            <div class="analysis-section">
              <h4>🎤 Análisis de Tono de Voz</h4>
              <div class="result-item">
                <strong>Emoción detectada:</strong>
                <mat-chip [class]="'emotion-' + lastAnalysis.voice_emotion_tone">
                  {{ lastAnalysis.voice_emotion_tone }} 
                  ({{ (lastAnalysis.tone_score * 100).toFixed(1) }}%)
                </mat-chip>
              </div>
              <div class="result-item" *ngIf="lastAnalysis.all_tone_scores">
                <strong>Todas las emociones de voz:</strong>
                <div class="emotion-scores">
                  <mat-chip *ngFor="let emotion of getEmotionKeys(lastAnalysis.all_tone_scores)"
                            [class]="'emotion-' + emotion">
                    {{ emotion }}: {{ (lastAnalysis.all_tone_scores[emotion] * 100).toFixed(1) }}%
                  </mat-chip>
                </div>
              </div>
            </div>
            
            <!-- Análisis de Texto -->
            <div class="analysis-section" *ngIf="lastAnalysis.text_sentiment">
              <h4>📝 Análisis de Contenido del Texto</h4>
              <div class="result-item">
                <strong>Sentimiento:</strong>
                <mat-chip [class]="'sentiment-' + lastAnalysis.text_sentiment">
                  {{ lastAnalysis.text_sentiment }} 
                  ({{ (lastAnalysis.text_sentiment_score! * 100).toFixed(1) }}%)
                </mat-chip>
              </div>
              <div class="result-item" *ngIf="lastAnalysis.text_emotion">
                <strong>Emoción del texto:</strong>
                <mat-chip [class]="'emotion-' + lastAnalysis.text_emotion">
                  {{ lastAnalysis.text_emotion }} 
                  ({{ (lastAnalysis.text_emotion_score! * 100).toFixed(1) }}%)
                </mat-chip>
              </div>
              <div class="result-item" *ngIf="lastAnalysis.text_polarity !== undefined">
                <strong>Polaridad:</strong>
                <span [class]="'polarity-' + (lastAnalysis.text_polarity! > 0 ? 'positive' : lastAnalysis.text_polarity! < 0 ? 'negative' : 'neutral')">
                  {{ lastAnalysis.text_polarity! > 0 ? 'Positivo' : lastAnalysis.text_polarity! < 0 ? 'Negativo' : 'Neutro' }}
                  ({{ lastAnalysis.text_polarity!.toFixed(2) }})
                </span>
              </div>
              <div class="result-item" *ngIf="lastAnalysis.all_text_sentiment_scores">
                <strong>Distribución de sentimientos:</strong>
                <div class="emotion-scores">
                  <mat-chip *ngFor="let sentiment of getEmotionKeys(lastAnalysis.all_text_sentiment_scores)"
                            [class]="'sentiment-' + sentiment">
                    {{ sentiment }}: {{ (lastAnalysis.all_text_sentiment_scores[sentiment] * 100).toFixed(1) }}%
                  </mat-chip>
                </div>
              </div>
            </div>
            
            <div class="result-item">
              <strong>Análisis combinado:</strong>
              <p>{{ lastAnalysis.combined_emotion }}</p>
            </div>
          </div>

          <!-- Respuesta del bot -->
          <div class="bot-response" *ngIf="lastBotQuestion">
            <h3>🤖 Pregunta del Bot</h3>
            <div class="bot-message">
              <p>{{ lastBotQuestion }}</p>
            </div>
          </div>

          <!-- Historial de conversación -->
          <div class="conversation-history" *ngIf="conversationTurns.length > 0">
            <div class="history-header">
              <h3>💬 Historial de Conversación</h3>
              <span class="turn-count">{{ conversationTurns.length }} {{ conversationTurns.length === 1 ? 'turno' : 'turnos' }}</span>
            </div>
            
            <!-- Indicador de más mensajes arriba -->
            <div class="scroll-indicator top" *ngIf="hasMoreMessagesAbove()">
              <mat-icon>keyboard_arrow_up</mat-icon>
              <span>Desliza para ver más mensajes</span>
            </div>
            
            <!-- Contenedor con scroll -->
            <div class="history-scroll-container" #historyContainer (scroll)="onHistoryScroll()">
              <div class="history-content">
                <div class="turn-item" 
                     *ngFor="let turn of conversationTurns; let i = index"
                     [class.recent]="isRecentTurn(i)"
                     [class.older]="!isRecentTurn(i)">
                  <div class="turn-header">
                    <span class="turn-number">Turno {{ turn.turnNumber }}</span>
                    <span class="turn-time">{{ turn.timestamp | date:'HH:mm:ss' }}</span>
                  </div>
              <div class="user-message">
                <div class="message-avatar user">
                  <mat-icon>person</mat-icon>
                </div>
                <div class="message-content">
                  <div class="message-bubble user-bubble">
                    <p class="message-text">{{ turn.userText }}</p>
                    <div class="message-meta">
                      <mat-chip [class]="'emotion-' + turn.userEmotion" class="emotion-chip-small">
                        🎤 {{ turn.userEmotion }} ({{ (turn.emotionConfidence * 100).toFixed(1) }}%)
                      </mat-chip>
                      <mat-chip *ngIf="turn.textSentiment" [class]="'sentiment-' + turn.textSentiment" class="emotion-chip-small">
                        📝 {{ turn.textSentiment }} ({{ (turn.textSentimentScore! * 100).toFixed(1) }}%)
                      </mat-chip>
                    </div>
                  </div>
                </div>
              </div>
                  <div class="bot-message">
                    <div class="message-avatar bot">
                      <mat-icon>smart_toy</mat-icon>
                    </div>
                    <div class="message-content">
                      <div class="message-bubble bot-bubble">
                        <p class="message-text">{{ turn.botQuestion }}</p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            
            <!-- Indicador de scroll al final -->
            <div class="scroll-indicator bottom" *ngIf="!isScrolledToBottom()" (click)="scrollToBottom()">
              <mat-icon>keyboard_arrow_down</mat-icon>
              <span>Ver últimos mensajes</span>
            </div>
          </div>

          <!-- Mensaje cuando no hay conversación -->
          <div class="empty-state" *ngIf="conversationTurns.length === 0 && !isRecording && !isProcessing">
            <mat-icon>record_voice_over</mat-icon>
            <p>Presiona "Iniciar Grabación" para comenzar una conversación</p>
          </div>
        </mat-card-content>
      </mat-card>
    </div>
  `,
  styles: [`
    .voice-recognition-container {
      max-width: 1200px;
      margin: 0 auto;
      padding: 20px;
    }

    mat-card {
      margin-bottom: 20px;
    }

    mat-card-header {
      margin-bottom: 20px;
    }

    mat-card-title {
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 24px;
    }

    .recording-status {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 15px;
      padding: 30px;
      background: #f5f5f5;
      border-radius: 8px;
      margin-bottom: 20px;
    }

    .recording-status p {
      font-size: 18px;
      font-weight: 500;
      color: #d32f2f;
    }

    .controls {
      display: flex;
      gap: 10px;
      margin-bottom: 20px;
      flex-wrap: wrap;
    }

    .controls button {
      min-width: 150px;
    }

    .processing {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 10px;
      padding: 20px;
      margin: 20px 0;
    }

    .analysis-result {
      background: #e3f2fd;
      padding: 20px;
      border-radius: 8px;
      margin: 20px 0;
    }

    .analysis-result h3 {
      margin-top: 0;
      color: #1976d2;
    }

    .result-item {
      margin: 15px 0;
    }

    .result-item strong {
      display: block;
      margin-bottom: 5px;
      color: #424242;
    }

    .result-item p {
      margin: 5px 0;
      font-style: italic;
      color: #616161;
    }

    .emotion-scores {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-top: 10px;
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

    .emotion-fear {
      background-color: #ff9800 !important;
      color: white !important;
    }

    .emotion-surprise {
      background-color: #9c27b0 !important;
      color: white !important;
    }

    .emotion-disgust {
      background-color: #795548 !important;
      color: white !important;
    }

    .analysis-section {
      margin: 20px 0;
      padding: 15px;
      background: rgba(255, 255, 255, 0.5);
      border-radius: 8px;
      border-left: 4px solid #1976d2;
    }

    .analysis-section h4 {
      margin-top: 0;
      margin-bottom: 15px;
      color: #1976d2;
      font-size: 16px;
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

    .polarity-positive {
      color: #4caf50;
      font-weight: bold;
    }

    .polarity-negative {
      color: #f44336;
      font-weight: bold;
    }

    .polarity-neutral {
      color: #9e9e9e;
      font-weight: bold;
    }

    .bot-response {
      background: #f1f8e9;
      padding: 20px;
      border-radius: 8px;
      margin: 20px 0;
    }

    .bot-response h3 {
      margin-top: 0;
      color: #558b2f;
    }

    .bot-message {
      background: white;
      padding: 15px;
      border-radius: 4px;
      border-left: 4px solid #558b2f;
    }

    .conversation-history {
      margin-top: 30px;
      background: #f5f5f5;
      border-radius: 12px;
      padding: 20px;
      position: relative;
    }

    .history-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 15px;
      padding-bottom: 15px;
      border-bottom: 2px solid #e0e0e0;
    }

    .history-header h3 {
      margin: 0;
      color: #424242;
      font-size: 20px;
    }

    .turn-count {
      background: #1976d2;
      color: white;
      padding: 6px 12px;
      border-radius: 20px;
      font-size: 12px;
      font-weight: 500;
    }

    .history-scroll-container {
      max-height: 500px;
      overflow-y: auto;
      overflow-x: hidden;
      padding: 10px;
      margin: 0 -10px;
      scroll-behavior: smooth;
      position: relative;
    }

    .history-scroll-container::-webkit-scrollbar {
      width: 8px;
    }

    .history-scroll-container::-webkit-scrollbar-track {
      background: #f1f1f1;
      border-radius: 4px;
    }

    .history-scroll-container::-webkit-scrollbar-thumb {
      background: #888;
      border-radius: 4px;
    }

    .history-scroll-container::-webkit-scrollbar-thumb:hover {
      background: #555;
    }

    .history-content {
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    .turn-item {
      background: white;
      padding: 16px;
      border-radius: 12px;
      border-left: 4px solid #1976d2;
      transition: all 0.3s ease;
      opacity: 1;
      transform: translateY(0);
    }

    .turn-item.recent {
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
      border-left-color: #4caf50;
    }

    .turn-item.older {
      opacity: 0.7;
      transform: scale(0.98);
      border-left-color: #9e9e9e;
    }

    .turn-item.older:hover {
      opacity: 1;
      transform: scale(1);
    }

    .turn-header {
      display: flex;
      justify-content: space-between;
      margin-bottom: 12px;
      font-size: 11px;
      color: #757575;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }

    .turn-number {
      font-weight: 600;
      color: #424242;
    }

    .user-message, .bot-message {
      display: flex;
      gap: 10px;
      margin: 8px 0;
      align-items: flex-start;
    }

    .message-avatar {
      width: 32px;
      height: 32px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }

    .message-avatar.user {
      background: linear-gradient(135deg, #2196f3, #1976d2);
      color: white;
    }

    .message-avatar.bot {
      background: linear-gradient(135deg, #4caf50, #388e3c);
      color: white;
    }

    .message-avatar mat-icon {
      font-size: 18px;
      width: 18px;
      height: 18px;
    }

    .message-content {
      flex: 1;
      min-width: 0;
    }

    .message-bubble {
      padding: 10px 14px;
      border-radius: 12px;
      word-wrap: break-word;
      box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    }

    .user-bubble {
      background: linear-gradient(135deg, #e3f2fd, #bbdefb);
      border-bottom-right-radius: 4px;
    }

    .bot-bubble {
      background: linear-gradient(135deg, #f1f8e9, #dcedc8);
      border-bottom-left-radius: 4px;
    }

    .message-text {
      margin: 0;
      line-height: 1.5;
      color: #333;
      font-size: 14px;
    }

    .message-meta {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-top: 6px;
    }

    .emotion-chip-small {
      font-size: 10px !important;
      height: 20px !important;
      padding: 0 8px !important;
    }

    .scroll-indicator {
      position: absolute;
      left: 50%;
      transform: translateX(-50%);
      background: rgba(25, 118, 210, 0.9);
      color: white;
      padding: 8px 16px;
      border-radius: 20px;
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 12px;
      cursor: pointer;
      z-index: 10;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
      transition: all 0.3s ease;
    }

    .scroll-indicator:hover {
      background: rgba(25, 118, 210, 1);
      transform: translateX(-50%) translateY(-2px);
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    }

    .scroll-indicator.top {
      top: 70px;
      animation: pulse 2s infinite;
    }

    .scroll-indicator.bottom {
      bottom: 20px;
    }

    .scroll-indicator mat-icon {
      font-size: 18px;
      width: 18px;
      height: 18px;
    }

    @keyframes pulse {
      0%, 100% {
        opacity: 0.8;
      }
      50% {
        opacity: 1;
      }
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

    .empty-state p {
      font-size: 18px;
    }
  `]
})
export class VoiceRecognitionComponent implements OnInit, OnDestroy, AfterViewInit {
  @ViewChild('historyContainer') historyContainer?: ElementRef<HTMLDivElement>;
  
  isRecording = false;
  isProcessing = false;
  recordingDuration = 0;
  private mediaRecorder?: MediaRecorder;
  private audioChunks: Blob[] = [];
  private recordingInterval?: any;
  private conversationContext: string = '';
  private readonly MAX_VISIBLE_TURNS = 3; // Mostrar últimos 3 turnos por defecto
  private shouldAutoScroll = true;

  lastAnalysis?: VoiceAnalysisResult;
  lastBotQuestion?: string;
  conversationTurns: ConversationTurn[] = [];
  isSaving = false;

  constructor(
    private voiceService: VoiceRecognitionService,
    private snackBar: MatSnackBar,
    private dialog: MatDialog
  ) {}

  ngOnInit(): void {
    // Verificar soporte de MediaRecorder
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      this.snackBar.open('Tu navegador no soporta grabación de audio', 'Cerrar', {
        duration: 5000
      });
    }
  }

  ngAfterViewInit(): void {
    // Scroll inicial al final si hay mensajes
    setTimeout(() => this.scrollToBottom(), 100);
  }

  isRecentTurn(index: number): boolean {
    // Los últimos MAX_VISIBLE_TURNS turnos son "recientes"
    return index >= this.conversationTurns.length - this.MAX_VISIBLE_TURNS;
  }

  hasMoreMessagesAbove(): boolean {
    if (!this.historyContainer) return false;
    const container = this.historyContainer.nativeElement;
    return container.scrollTop > 50; // Si hay scroll hacia arriba
  }

  isScrolledToBottom(): boolean {
    if (!this.historyContainer) return true;
    const container = this.historyContainer.nativeElement;
    const threshold = 50; // Margen de error
    return container.scrollHeight - container.scrollTop - container.clientHeight < threshold;
  }

  onHistoryScroll(): void {
    // Detectar si el usuario está scrolleando manualmente
    if (this.historyContainer) {
      const container = this.historyContainer.nativeElement;
      const isAtBottom = container.scrollHeight - container.scrollTop - container.clientHeight < 50;
      this.shouldAutoScroll = isAtBottom;
    }
  }

  scrollToBottom(): void {
    if (this.historyContainer) {
      const container = this.historyContainer.nativeElement;
      setTimeout(() => {
        container.scrollTo({
          top: container.scrollHeight,
          behavior: 'smooth'
        });
        this.shouldAutoScroll = true;
      }, 100);
    }
  }

  openConversationsDialog(): void {
    const dialogRef = this.dialog.open(ConversationsDialogComponent, {
      width: '90%',
      maxWidth: '1200px',
      height: '80vh',
      data: {}
    });

    dialogRef.afterClosed().subscribe(result => {
      if (result && result.conversation) {
        // Cargar la conversación seleccionada
        this.loadConversation(result.conversation);
      }
    });
  }

  loadConversation(conversation: any): void {
    if (conversation.turns && conversation.turns.length > 0) {
      this.conversationTurns = conversation.turns.map((turn: any) => ({
        turnNumber: turn.turnNumber,
        userText: turn.userText,
        userEmotion: turn.userEmotion,
        emotionConfidence: turn.emotionConfidence,
        botQuestion: turn.botQuestion,
        timestamp: new Date(turn.createdAt),
        textSentiment: turn.textSentiment,
        textSentimentScore: turn.textSentimentScore,
        textEmotion: turn.textEmotion,
        textEmotionScore: turn.textEmotionScore,
        textPolarity: turn.textPolarity
      }));
      
      this.snackBar.open(`Conversación cargada: ${conversation.turns.length} turnos`, 'Cerrar', {
        duration: 3000
      });
      
      // Scroll al final
      setTimeout(() => this.scrollToBottom(), 200);
    }
  }

  ngOnDestroy(): void {
    this.stopRecording();
  }

  async startRecording(): Promise<void> {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      
      this.mediaRecorder = new MediaRecorder(stream, {
        mimeType: 'audio/webm;codecs=opus'
      });

      this.audioChunks = [];
      
      this.mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          this.audioChunks.push(event.data);
        }
      };

      this.mediaRecorder.onstop = () => {
        this.processAudio();
        stream.getTracks().forEach(track => track.stop());
      };

      this.isRecording = true;
      this.recordingDuration = 0;
      this.mediaRecorder.start();

      // Contador de duración
      this.recordingInterval = setInterval(() => {
        this.recordingDuration++;
      }, 1000);

      this.snackBar.open('Grabación iniciada', 'Cerrar', {
        duration: 2000
      });

    } catch (error) {
      console.error('Error al acceder al micrófono:', error);
      this.snackBar.open('Error al acceder al micrófono. Verifica los permisos.', 'Cerrar', {
        duration: 5000
      });
    }
  }

  stopRecording(): void {
    if (this.mediaRecorder && this.isRecording) {
      this.mediaRecorder.stop();
      this.isRecording = false;
      
      if (this.recordingInterval) {
        clearInterval(this.recordingInterval);
        this.recordingInterval = undefined;
      }

      this.snackBar.open('Grabación detenida', 'Cerrar', {
        duration: 2000
      });
    }
  }

  private async processAudio(): Promise<void> {
    if (this.audioChunks.length === 0) {
      this.snackBar.open('No se capturó audio', 'Cerrar', {
        duration: 3000
      });
      return;
    }

    this.isProcessing = true;

    try {
      // Crear blob de audio
      const audioBlob = new Blob(this.audioChunks, { type: 'audio/webm;codecs=opus' });
      
      // Verificar que el blob tenga datos
      if (audioBlob.size === 0) {
        this.snackBar.open('El audio está vacío', 'Cerrar', {
          duration: 3000
        });
        this.isProcessing = false;
        return;
      }
      
      console.log(`Audio capturado: ${audioBlob.size} bytes, tipo: ${audioBlob.type}`);
      
      // Convertir WebM a WAV usando AudioContext (más compatible)
      this.convertToWav(audioBlob).then(wavBlob => {
        console.log(`Audio convertido a WAV: ${wavBlob.size} bytes`);
        
        // Analizar voz con el WAV
        this.voiceService.analyzeVoice(wavBlob).subscribe({
          next: (analysis) => this.handleAnalysisResult(analysis),
          error: (error) => {
            console.error('Error al analizar voz:', error);
            this.isProcessing = false;
            const errorMessage = error.message || 'Error al analizar el audio';
            this.snackBar.open(errorMessage, 'Cerrar', {
              duration: 5000
            });
          }
        });
      }).catch(error => {
        console.error('Error convirtiendo audio a WAV:', error);
        // Si falla la conversión, intentar con el WebM original
        console.log('Intentando con WebM original...');
        this.voiceService.analyzeVoice(audioBlob).subscribe({
          next: (analysis) => this.handleAnalysisResult(analysis),
          error: (error) => {
            console.error('Error al analizar voz:', error);
            this.isProcessing = false;
            const errorMessage = error.message || 'Error al analizar el audio. Asegúrate de que ffmpeg esté instalado para soportar WebM.';
            this.snackBar.open(errorMessage, 'Cerrar', {
              duration: 5000
            });
          }
        });
      });

    } catch (error) {
      console.error('Error al procesar audio:', error);
      this.isProcessing = false;
      this.snackBar.open('Error al procesar el audio', 'Cerrar', {
        duration: 5000
      });
    }
  }

  private async convertToWav(audioBlob: Blob): Promise<Blob> {
    return new Promise((resolve, reject) => {
      const audioContext = new (window.AudioContext || (window as any).webkitAudioContext)();
      const fileReader = new FileReader();
      
      fileReader.onload = async (e) => {
        try {
          const arrayBuffer = e.target?.result as ArrayBuffer;
          const audioBuffer = await audioContext.decodeAudioData(arrayBuffer);
          
          // Convertir a WAV
          const wav = this.audioBufferToWav(audioBuffer);
          const wavBlob = new Blob([wav], { type: 'audio/wav' });
          resolve(wavBlob);
        } catch (error) {
          reject(error);
        }
      };
      
      fileReader.onerror = reject;
      fileReader.readAsArrayBuffer(audioBlob);
    });
  }

  private audioBufferToWav(buffer: AudioBuffer): ArrayBuffer {
    const length = buffer.length;
    const numberOfChannels = buffer.numberOfChannels;
    const sampleRate = buffer.sampleRate;
    const bytesPerSample = 2;
    const blockAlign = numberOfChannels * bytesPerSample;
    const byteRate = sampleRate * blockAlign;
    const dataSize = length * blockAlign;
    const bufferSize = 44 + dataSize;
    const arrayBuffer = new ArrayBuffer(bufferSize);
    const view = new DataView(arrayBuffer);
    
    // WAV header
    const writeString = (offset: number, string: string) => {
      for (let i = 0; i < string.length; i++) {
        view.setUint8(offset + i, string.charCodeAt(i));
      }
    };
    
    writeString(0, 'RIFF');
    view.setUint32(4, bufferSize - 8, true);
    writeString(8, 'WAVE');
    writeString(12, 'fmt ');
    view.setUint32(16, 16, true);
    view.setUint16(20, 1, true);
    view.setUint16(22, numberOfChannels, true);
    view.setUint32(24, sampleRate, true);
    view.setUint32(28, byteRate, true);
    view.setUint16(32, blockAlign, true);
    view.setUint16(34, 16, true);
    writeString(36, 'data');
    view.setUint32(40, dataSize, true);
    
    // Convertir float32 a int16
    let offset = 44;
    for (let i = 0; i < length; i++) {
      for (let channel = 0; channel < numberOfChannels; channel++) {
        const sample = Math.max(-1, Math.min(1, buffer.getChannelData(channel)[i]));
        view.setInt16(offset, sample < 0 ? sample * 0x8000 : sample * 0x7FFF, true);
        offset += 2;
      }
    }
    
    return arrayBuffer;
  }

  private handleAnalysisResult(analysis: VoiceAnalysisResult): void {
    this.lastAnalysis = analysis;
    
    // Debug: verificar que all_tone_scores se recibió correctamente
    console.log('📊 Análisis recibido en frontend:', analysis);
    if (analysis.all_tone_scores) {
      console.log('✅ all_tone_scores recibido:', analysis.all_tone_scores);
      console.log('   Tipo:', typeof analysis.all_tone_scores);
      console.log('   Longitud:', Object.keys(analysis.all_tone_scores).length);
      console.log('   Ejemplo:', Object.entries(analysis.all_tone_scores).slice(0, 3));
    } else {
      console.warn('⚠️ all_tone_scores NO está presente en el análisis');
    }
    
    // Generar pregunta del bot con análisis de texto
    this.voiceService.generateBotQuestion(
      analysis.transcription,
      analysis.voice_emotion_tone,
      this.conversationContext,
      analysis.text_sentiment,
      analysis.text_emotion,
      analysis.text_polarity
    ).subscribe({
      next: (botResponse) => {
        this.lastBotQuestion = botResponse.question;
        
        // Agregar a historial
        const turn: ConversationTurn = {
          turnNumber: this.conversationTurns.length + 1,
          userText: analysis.transcription,
          userEmotion: analysis.voice_emotion_tone,
          emotionConfidence: analysis.tone_score,
          botQuestion: botResponse.question,
          timestamp: new Date(),
          // Análisis de texto
          textSentiment: analysis.text_sentiment,
          textSentimentScore: analysis.text_sentiment_score,
          textEmotion: analysis.text_emotion,
          textEmotionScore: analysis.text_emotion_score,
          textPolarity: analysis.text_polarity
        };
        
        this.conversationTurns.push(turn);
        
        // Actualizar contexto
        this.updateConversationContext();
        
        // Auto-scroll al final si el usuario estaba al final
        if (this.shouldAutoScroll) {
          setTimeout(() => this.scrollToBottom(), 200);
        }
        
        this.isProcessing = false;
        this.snackBar.open('Análisis completado', 'Cerrar', {
          duration: 2000
        });
      },
      error: (error) => {
        console.error('Error al generar pregunta del bot:', error);
        this.isProcessing = false;
        this.snackBar.open('Error al generar pregunta del bot', 'Cerrar', {
          duration: 5000
        });
      }
    });
  }

  private updateConversationContext(): void {
    if (this.conversationTurns.length > 0) {
      const recentTurns = this.conversationTurns.slice(-2);
      this.conversationContext = recentTurns.map(turn => 
        `Usuario: "${turn.userText}" (Emoción: ${turn.userEmotion})\nBot: "${turn.botQuestion}"`
      ).join('\n\n');
    }
  }

  clearConversation(): void {
    this.conversationTurns = [];
    this.lastAnalysis = undefined;
    this.lastBotQuestion = undefined;
    this.conversationContext = '';
    this.snackBar.open('Conversación limpiada', 'Cerrar', {
      duration: 2000
    });
  }

  saveCurrentConversation(): void {
    if (this.conversationTurns.length === 0) {
      this.snackBar.open('No hay turnos para guardar', 'Cerrar', {
        duration: 3000
      });
      return;
    }

    this.isSaving = true;

    // Preparar datos de la conversación
    const conversationData = {
      totalTurns: this.conversationTurns.length,
      summary: this.generateConversationSummary(),
      turns: this.conversationTurns.map(turn => ({
        turnNumber: turn.turnNumber,
        userText: turn.userText,
        userEmotion: turn.userEmotion,
        emotionConfidence: turn.emotionConfidence,
        textSentiment: turn.textSentiment,
        textSentimentScore: turn.textSentimentScore,
        textEmotion: turn.textEmotion,
        textEmotionScore: turn.textEmotionScore,
        textPolarity: turn.textPolarity,
        botQuestion: turn.botQuestion,
        ollamaModel: 'deepseek-r1:8b'
      }))
    };

    console.log('💾 Guardando conversación:', conversationData);

    this.voiceService.saveConversation(conversationData).subscribe({
      next: (response) => {
        console.log('✅ Conversación guardada:', response);
        this.isSaving = false;
        this.snackBar.open(`Conversación guardada exitosamente (${this.conversationTurns.length} turnos)`, 'Cerrar', {
          duration: 3000
        });
      },
      error: (error) => {
        console.error('❌ Error guardando conversación:', error);
        this.isSaving = false;
        this.snackBar.open('Error al guardar la conversación', 'Cerrar', {
          duration: 5000
        });
      }
    });
  }

  private generateConversationSummary(): string {
    if (this.conversationTurns.length === 0) {
      return 'Conversación vacía';
    }

    const emotions = this.conversationTurns.map(t => t.userEmotion);
    const mostCommonEmotion = this.getMostFrequent(emotions);
    const avgConfidence = this.conversationTurns.reduce((sum, t) => sum + t.emotionConfidence, 0) / this.conversationTurns.length;

    return `Conversación con ${this.conversationTurns.length} turnos. ` +
           `Emoción predominante: ${mostCommonEmotion} (confianza promedio: ${(avgConfidence * 100).toFixed(1)}%)`;
  }

  private getMostFrequent(arr: string[]): string {
    const counts: { [key: string]: number } = {};
    arr.forEach(item => {
      counts[item] = (counts[item] || 0) + 1;
    });
    return Object.keys(counts).reduce((a, b) => counts[a] > counts[b] ? a : b, arr[0] || 'neutral');
  }

  getEmotionKeys(emotions: { [key: string]: number }): string[] {
    return Object.keys(emotions);
  }
}
