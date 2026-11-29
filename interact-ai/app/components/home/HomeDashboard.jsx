import { useEffect, useState } from "react";
import { WelcomeBanner } from "./WelcomeBanner";
import { StatsGrid } from "./StatsGrid";
import { FaqsSection } from "./FaqsSection";
import { getHomeDashboard } from "./getHomeDashboard";

const EMPTY_STATS = [
  { id: "resolved", icon: "chat", label: "Resolved Query", value: "—" },
  { id: "buys", icon: "cart", label: "Product Buys", value: "—" },
  { id: "agents", icon: "person", label: "Total Agents", value: "—" },
  { id: "conversations", icon: "email", label: "Conversations", value: "—" },
];

/**
 * Full Home page layout — welcome, stats from API, FAQs.
 */
export function HomeDashboard({ widgetEnabled = true }) {
  const [stats, setStats] = useState(EMPTY_STATS);
  const [status, setStatus] = useState("loading"); // loading | ready | error

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const nextStats = await getHomeDashboard();
        if (!cancelled) {
          setStats(nextStats);
          setStatus("ready");
        }
      } catch (error) {
        console.error(error);
        if (!cancelled) {
          setStatus("error");
        }
      }
    }

    load();
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <s-stack direction="block" gap="large">
      <WelcomeBanner widgetEnabled={widgetEnabled} />

      {status === "loading" && (
        <s-paragraph color="subdued">Loading dashboard…</s-paragraph>
      )}

      {status === "error" && (
        <s-banner tone="critical">
          Could not load dashboard stats. Is the FastAPI backend running?
        </s-banner>
      )}

      <StatsGrid stats={stats} />
      <FaqsSection />
    </s-stack>
  );
}
