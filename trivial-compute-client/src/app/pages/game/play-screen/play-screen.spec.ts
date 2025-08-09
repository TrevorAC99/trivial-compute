import { ComponentFixture, TestBed } from '@angular/core/testing';

import { PlayScreen } from './play-screen';

describe('PlayScreen', () => {
  let component: PlayScreen;
  let fixture: ComponentFixture<PlayScreen>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [PlayScreen]
    })
      .compileComponents();

    fixture = TestBed.createComponent(PlayScreen);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
