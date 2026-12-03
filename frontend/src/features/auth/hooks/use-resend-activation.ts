import { useToast } from "@/components/shared/toast";
import { useResendActivationMutation } from "../slices/auth-api-slice";
import { extractErrorMessage } from "@/utils";
import { useTranslations } from "next-intl";

export function useResendActivation() {
  const t = useTranslations("auth.login");
  const { showToast } = useToast();
  const [resendActivation, { isLoading }] = useResendActivationMutation();

  const handleResendActivation = async (email: string) => {
    try {
      await resendActivation({ email }).unwrap();
      showToast(t("activation_sent"), "success");
    } catch (e) {
      showToast(extractErrorMessage(e), "error");
    }
  };

  return { handleResendActivation, isLoading };
}
