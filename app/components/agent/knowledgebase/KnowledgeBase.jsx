import { KnowledgeBaseForm } from "./KnowledgeBaseForm";
import { KnowledgeBaseList } from "./KnowledgeBaseList";

/**
 * Knowledge Base tab.
 */
export function KnowledgeBase({ items, onCreate }) {
  return (
    <s-stack direction="block" gap="large">
      <KnowledgeBaseForm onCreate={onCreate} />
      <KnowledgeBaseList items={items} />
    </s-stack>
  );
}
