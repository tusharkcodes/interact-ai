import { boundary } from "@shopify/shopify-app-react-router/server";
import { authenticate } from "../shopify.server";
import { HomeDashboard } from "../components/home/HomeDashboard";

export const loader = async ({ request }) => {
  await authenticate.admin(request);
  return null;
};

export default function Index() {
  return (
    <s-page heading="Home">
      <HomeDashboard widgetEnabled />
    </s-page>
  );
}

export const headers = (headersArgs) => boundary.headers(headersArgs);
