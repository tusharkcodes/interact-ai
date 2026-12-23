import { useState } from "react";
import styles from "./customization.module.css";

export function SettingsSection({
  icon,
  title,
  defaultOpen = false,
  children,
}) {
  const [open, setOpen] = useState(defaultOpen);

  return (
    <div className={styles.sectionCard}>
      <button
        type="button"
        className={styles.sectionToggle}
        onClick={() => setOpen((prev) => !prev)}
        aria-expanded={open}
      >
        <span className={styles.sectionTitle}>
          <s-icon type={icon} />
          {title}
        </span>
        <s-icon type={open ? "chevron-up" : "chevron-down"} />
      </button>
      {open ? <div className={styles.sectionBody}>{children}</div> : null}
    </div>
  );
}
