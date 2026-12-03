import { AuthFormHeader } from "@/features/auth/components/auth-form-header";
import { LoginForm } from "@/features/auth/components/forms";
import { cn } from "@/lib/utils/cn";
import { createMetadata } from "@/utils";
import { getTranslations } from "next-intl/server";
import styles from "../auth-page.module.css";

export async function generateMetadata() {
  return createMetadata({ namespace: "auth.login", robots: { index: false, follow: false } });
}

export default async function LoginPage() {
  const t = await getTranslations("auth.login");

  return (
    <>
      <div className={cn("w-full overflow-hidden", styles.pageWrapper)}>
        <div className={cn("login-page", styles.section)}>
          <div className={cn("container", styles.container)}>
            <div className={styles.flexCenter}>
              <AuthFormHeader
                linkHref="/register"
                linkText={t("sign_up")}
                staticText={t("do_not_have_account")}
                title={t("title")}
              >
                <LoginForm />
              </AuthFormHeader>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
