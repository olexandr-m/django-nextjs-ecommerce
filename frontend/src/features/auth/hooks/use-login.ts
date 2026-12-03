import { useToast } from "@/components/shared/toast";
import { useLoginMutation } from "../slices/auth-api-slice";
import { useRouter } from "@/lib/i18n/routing";
import { TLoginSchema } from "../schemas";
import { extractErrorMessage, setServerFieldErrors } from "@/utils";
import { useTranslations } from "next-intl";
import { UseFormSetError } from "react-hook-form";

export function useLogin() {
  const t = useTranslations("auth.login");
  const { showToast } = useToast();
  const [login, { isLoading }] = useLoginMutation();
  const router = useRouter();

  const handleLogin = async (
    values: TLoginSchema,
    setError: UseFormSetError<TLoginSchema>,
    reset: () => void,
  ) => {
    try {
      const response = await login(values).unwrap();
      const newToken = response.data?.pending_token;

      if (!newToken) throw new Error();

      localStorage.setItem("pendingToken", newToken);
      showToast(t("success_login_message"), "success");
      router.push("/verify-otp");
      reset();
    } catch (e) {
      setServerFieldErrors(e, setError);
      showToast(extractErrorMessage(e), "error");
    }
  };

  return { handleLogin, isLoading };
}
