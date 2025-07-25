import { TestBed } from '@angular/core/testing';

import { GameRealTimeDataService } from './game-real-time-data-service';

describe('GameRealTimeDataService', () => {
  let service: GameRealTimeDataService;

  beforeEach(() => {
    TestBed.configureTestingModule({});
    service = TestBed.inject(GameRealTimeDataService);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });
});
