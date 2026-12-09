import winsound

# [위험] 판정 시 긴급 경보음 (주파수 1000Hz로 0.3초씩 3번 울림)
for _ in range(3):
  winsound.Beep(1000, 300)  # Beep(주파수Hz, 지속시간ms)

# [주의] 판정 시 부드러운 윈도우 시스템 경고음
winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)