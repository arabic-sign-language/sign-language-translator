import { useEffect, useState } from "react";
import { getHealth } from "../api/client.js";

// يسأل الباك إند كل 5 ثواني: شغال؟ وأي مودل محمّل؟
export function useHealth(intervalMs = 5000) {
  const [health, setHealth] = useState(null); // null = ما ندري لسه
  const [online, setOnline] = useState(false);

  useEffect(() => {
    let alive = true;
    const check = () =>
      getHealth()
        .then((h) => alive && (setHealth(h), setOnline(true)))
        .catch(() => alive && setOnline(false));
    check();
    const id = setInterval(check, intervalMs);
    return () => {
      alive = false;
      clearInterval(id);
    };
  }, [intervalMs]);

  return { health, online };
}
