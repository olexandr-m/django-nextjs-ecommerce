import { useToast } from "@/components/shared/toast";
import { useActivateMutation } from "../slices/auth-api-slice";
import { ActivateData } from "../types/api";
import { useTranslations } from "next-intl";
import { useEffect, useRef } from "react";

export function useActivate({ uid, token }: ActivateData) {
  const hasActivated = useRef(false);
  const t = useTranslations("auth.activation");
  const { showToast } = useToast();

  const [activate, mutationState] = useActivateMutation();
  const { isSuccess, isError, error, reset } = mutationState;

  useEffect(() => {
    hasActivated.current = false;
  }, [uid, token]);

  const handleRetry = () => {
    reset();
    activate({ uid, token });
  };

  useEffect(() => {
    if (uid && token && !hasActivated.current) {
      activate({ uid, token });
      hasActivated.current = true;
    }
  }, [uid, token, activate]);

  useEffect(() => {
    if (isSuccess) {
      showToast(t("success"), "success");
    } else if (isError && error) {
      showToast(t("error"), "error");
    }
  }, [isSuccess, isError, error, showToast, t]);

  return {
    ...mutationState,
    handleRetry,
  };
}
