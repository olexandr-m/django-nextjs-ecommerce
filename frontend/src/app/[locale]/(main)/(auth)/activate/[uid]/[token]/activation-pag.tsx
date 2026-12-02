"use client";

import { AuthFormHeader } from "@/features/auth/components/auth-form-header";
import { Button } from "@/components/ui";
import { useActivate } from "@/features/auth/hooks/use-activate";
import { Link } from "@/lib/i18n/routing";
import { cn } from "@/lib/utils/cn";
import { ActivateData } from "@/features/auth/types/api";
import { CheckCircleIcon, ExclamationCircleIcon } from "@heroicons/react/24/outline";
import { useTranslations } from "next-intl";
import { use } from "react";

import styles from "./activation-page.module.css";

export default function ActivationPage({ params }: { params: Promise<ActivateData> }) {
  const t = useTranslations("auth.activation");
  const { uid, token } = use(params);

  const { isLoading, isSuccess, isError, handleRetry } = useActivate({ uid, token });

  const renderHeading = () => {
    if (isLoading) {
      return <span className={styles.activating}>{t("activating")}</span>;
    }
    if (isSuccess) {
      return (
        <div className={styles.statusWrapper}>
          <CheckCircleIcon className={cn(styles.icon, styles.success)} />
          <span>{t("success")}</span>
        </div>
      );
    }
    if (isError) {
      return (
        <div>
          <div className={styles.statusWrapper}>
            <ExclamationCircleIcon className={cn(styles.icon, styles.error)} />
            <span>{t("error")}</span>
          </div>
          <Button className={styles.retryButton} variant="link" onClick={handleRetry}>
            {t("retry")}
          </Button>
        </div>
      );
    }
    return null;
  };

  return (
    <div className={styles.container} data-testid="activation-page">
      <div className={styles.inner}>
        <AuthFormHeader>
          <div className={styles.contentWrapper}>
            <h3 className={styles.heading}>{renderHeading()}</h3>

            {(isError || isSuccess) && (
              <Link className={cn("btn--primary style2", styles.button)} href="/login">
                {t("button")}
              </Link>
            )}
          </div>
        </AuthFormHeader>
      </div>
    </div>
  );
}
