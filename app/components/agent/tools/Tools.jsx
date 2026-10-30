import { CreateToolForm } from "./CreateToolForm";
import { ToolsList } from "./ToolsList";

/**
 * Tools tab.
 */
export function Tools({ tools, onCreate }) {
  return (
    <s-stack direction="block" gap="large">
      <CreateToolForm onCreate={onCreate} />
      <ToolsList tools={tools} />
    </s-stack>
  );
}
