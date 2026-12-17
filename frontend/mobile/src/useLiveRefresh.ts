import { useCallback, useRef } from 'react';
import { AppState } from 'react-native';
import { useFocusEffect } from '@react-navigation/native';

/** Refresh visible data only. Avoid overlapping requests on slow connections. */
export function useLiveRefresh(refresh: () => Promise<void>, enabled = true) {
  const current = useRef(refresh);
  current.current = refresh;
  useFocusEffect(useCallback(() => {
    if (!enabled) return;
    let pending = false;
    const tick = async () => {
      if (pending || AppState.currentState !== 'active') return;
      pending = true;
      try { await current.current(); } finally { pending = false; }
    };
    const timer = setInterval(tick, 20000);
    const listener = AppState.addEventListener('change', state => { if (state === 'active') void tick(); });
    return () => { clearInterval(timer); listener.remove(); };
  }, [enabled]));
}
