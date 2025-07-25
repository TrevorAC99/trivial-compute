import { Injectable, NgZone } from '@angular/core';
import { Observable, Subject } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class GameRealTimeDataService {
  private socket?: WebSocket;
  private messagesSubject = new Subject<any>();
  public messages$ = this.messagesSubject.asObservable();

  constructor(private ngZone: NgZone) {}

  connect(gameId: number): void {
    if (this.socket) {
      this.disconnect();
    }

    const url = `ws://localhost:8000/ws/game/${gameId}`;
    this.socket = new WebSocket(url);

    this.socket.onopen = () => {
      console.log('WebSocket connected');
    };

    this.socket.onmessage = (event) => {
      this.ngZone.run(() => {
        try {
          const data = JSON.parse(event.data);
          this.messagesSubject.next(data);
        } catch (e) {
          console.error('Error parsing WebSocket message', e);
        }
      });
    };

    this.socket.onclose = () => {
      console.log('WebSocket disconnected');
      this.socket = undefined;
    };

    this.socket.onerror = (error) => {
      console.error('WebSocket error', error);
    };
  }

  disconnect(): void {
    if (this.socket) {
      this.socket.close();
      this.socket = undefined;
    }
  }

  sendMessage(data: any): void {
    if (this.socket && this.socket.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify(data));
    } else {
      console.warn('WebSocket not connected, cannot send message');
    }
  }
}
