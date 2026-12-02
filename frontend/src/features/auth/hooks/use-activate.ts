import { useToast } from "@/components/shared/toast";
import { useActivateMutation } from "../slices/auth-api-slice";
import { ActivateData } from "../types/api";
import { useTranslations } from "next-intl";
import { useEffect, useRef } from "react";

export function useActivate({ uid, token }: ActivateData) {
  const activatedKeyRef = useRef<string | null>(null);
  const t = useTranslations("auth.activation");
  const { showToast } = useToast();

  const [activate, mutationState] = useActivateMutation();
  const { isSuccess, isError, error, reset } = mutationState;

  const handleRetry = () => {
    reset();
    activate({ uid, token });
  };

  useEffect(() => {
    const key = `${uid}:${token}`;
    if (uid && token && activatedKeyRef.current !== key) {
      activatedKeyRef.current = key;
      activate({ uid, token });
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
