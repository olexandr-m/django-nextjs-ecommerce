import { createMetadata } from "@/utils";
import ActivationPage from "./activation-pag";
import { Suspense } from "react";

interface ActivationParams {
  uid: string;
  token: string;
}

interface PageProps {
  params: Promise<ActivationParams>;
}

export async function generateMetadata() {
  return createMetadata({ namespace: "auth.activation", robots: { index: false, follow: false } });
}

export default function ActivationServerPage({ params }: PageProps) {
  return (
    <Suspense fallback={null}>
      <ActivationPage params={params} />
    </Suspense>
  );
}
