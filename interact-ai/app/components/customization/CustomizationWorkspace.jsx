import { useEffect, useMemo, useState } from "react";
import {
  get_Widget_Customization,
  save_Widget_Customization,
} from "../../services/api/customization/customization.js";
import { AppearanceSettings } from "./AppearanceSettings";
import { ComingNextPanel } from "./ComingNextPanel";
import { CustomizationTabNav, TABS } from "./CustomizationTabNav";
import {
  CUSTOMIZATION_CHANNEL,
  mergeWidgetConfigs,
  setNestedValue,
} from "./defaults";
import { MessagesSettings } from "./MessagesSettings";
import { WidgetPreview } from "./WidgetPreview";
import styles from "./customization.module.css";

const COMING_NEXT_TABS = {
  "input-voice": "Input & Voice",
  shopping: "Shopping",
  behavior: "Behavior",
  content: "Content",
  advanced: "Advanced",
};

export function CustomizationWorkspace() {
  const [activeTab, setActiveTab] = useState("appearance");
  const [configs, setConfigs] = useState(() => mergeWidgetConfigs());
  const [savedSnapshot, setSavedSnapshot] = useState(() =>
    JSON.stringify(mergeWidgetConfigs()),
  );
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const dirty = useMemo(
    () => JSON.stringify(configs) !== savedSnapshot,
    [configs, savedSnapshot],
  );

  useEffect(() => {
    let cancelled = false;

    async function loadSettings() {
      setLoading(true);
      setError("");
      try {
        const response = await get_Widget_Customization(CUSTOMIZATION_CHANNEL);
        const next = mergeWidgetConfigs(
          response?.data?.widget_settings?.configs,
        );
        if (!cancelled) {
          setConfigs(next);
          setSavedSnapshot(JSON.stringify(next));
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err?.response?.data?.detail ||
              "Could not load widget customization.",
          );
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    loadSettings();
    return () => {
      cancelled = true;
    };
  }, []);

  function handleChange(path, value) {
    setSuccess("");
    setConfigs((prev) => setNestedValue(prev, path, value));
  }

  async function handleSave() {
    if (saving) return;
    setSaving(true);
    setError("");
    setSuccess("");
    try {
      const response = await save_Widget_Customization(
        configs,
        CUSTOMIZATION_CHANNEL,
      );
      const next = mergeWidgetConfigs(
        response?.data?.widget_settings?.configs || configs,
      );
      setConfigs(next);
      setSavedSnapshot(JSON.stringify(next));
      setSuccess("Widget customization saved.");
    } catch (err) {
      setError(
        err?.response?.data?.detail || "Could not save widget customization.",
      );
    } finally {
      setSaving(false);
    }
  }

  const activeTabLabel =
    TABS.find((tab) => tab.id === activeTab)?.label || "Customization";

  return (
    <s-stack direction="block" gap="large">
      {error ? <s-banner tone="critical">{error}</s-banner> : null}
      {success ? <s-banner tone="success">{success}</s-banner> : null}
      {dirty ? (
        <s-banner tone="warning">You have unsaved customization changes.</s-banner>
      ) : null}

      <div className={styles.toolbar}>
        <s-badge tone="success">Live preview</s-badge>
        <s-button
          variant="primary"
          onClick={handleSave}
          disabled={saving || loading}
        >
          {saving ? "Saving..." : "Save"}
        </s-button>
      </div>

      <CustomizationTabNav activeTab={activeTab} onChange={setActiveTab} />

      <div className={styles.layout}>
        <div className={styles.settingsColumn}>
          {loading ? (
            <s-section>
              <s-spinner accessibilityLabel="Loading customization" />
            </s-section>
          ) : (
            <>
              {activeTab === "appearance" ? (
                <AppearanceSettings configs={configs} onChange={handleChange} />
              ) : null}
              {activeTab === "messages" ? (
                <MessagesSettings configs={configs} onChange={handleChange} />
              ) : null}
              {COMING_NEXT_TABS[activeTab] ? (
                <ComingNextPanel title={COMING_NEXT_TABS[activeTab]} />
              ) : null}
            </>
          )}
          <s-paragraph color="subdued">
            {/* {activeTabLabel} settings update the storefront preview immediately.
            Click Save to store them for this shop. */}
          </s-paragraph>
        </div>

        <div className={styles.previewColumn}>
          <WidgetPreview configs={configs} />
        </div>
      </div>
    </s-stack>
  );
}
