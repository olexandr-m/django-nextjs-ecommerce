"use client";

import { FormField } from "@/components/shared/form-field";
import { Button } from "@/components/ui";
import { useLogin, useResendActivation } from "../../hooks";
import { Link } from "@/lib/i18n/routing";
import { cn } from "@/lib/utils/cn";
import { loginSchema, TLoginSchema } from "../../schemas";
import { EnvelopeIcon } from "@heroicons/react/24/solid";
import { zodResolver } from "@hookform/resolvers/zod";
import { useTranslations } from "next-intl";
import { useForm } from "react-hook-form";
import styles from "./auth-form.module.css";

export function LoginForm() {
  const t = useTranslations("auth.login");
  const tValidation = useTranslations("validation");
  const schema = loginSchema(tValidation);
  const { handleLogin, isLoading } = useLogin();
  const { handleResendActivation, isLoading: isResending } = useResendActivation();

  const {
    register,
    handleSubmit,
    setError,
    reset,
    trigger,
    getValues,
    formState: { errors },
  } = useForm<TLoginSchema>({
    resolver: zodResolver(schema),
    mode: "onTouched",
    defaultValues: {
      email: "",
      password: "",
    },
  });

  const onSubmit = (values: TLoginSchema) => handleLogin(values, setError, reset);
  const onResendClick = async () => {
    if (await trigger("email")) {
      await handleResendActivation(getValues("email"));
    }
  };

  return (
    <main>
      <form className={styles.authForm} noValidate role="form" onSubmit={handleSubmit(onSubmit)}>
        <FormField
          autoComplete="email"
          errors={errors}
          name="email"
          placeholder={t("email")}
          register={register}
        />

        <FormField
          autoComplete="new-password"
          errors={errors}
          isPassword={true}
          name="password"
          placeholder={t("password")}
          register={register}
        />

        <Link className={styles.authLink} href="/forgot-password">
          {t("forgot_password")}
        </Link>

        <Button className={cn("btn--primary style2", styles.authButton)} loading={isLoading} type="submit">
          {t("button")}
        </Button>

        <div className={styles.footerRow}>
          <Button
            className={styles.authLink}
            disabled={isResending}
            loading={isResending}
            type="button"
            variant="link"
            onClick={onResendClick}
          >
            {!isResending && <EnvelopeIcon className={styles.icon} />}
            {t("resend_activation")}
          </Button>
        </div>
      </form>
    </main>
  );
}
