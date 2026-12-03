import { requiredString } from "@/lib/validations/rules";
import * as z from "zod";

export const loginSchema = (t: (key: string) => string) =>
  z
    .object({
      email: requiredString(t, "email").pipe(z.email({ message: t("email.invalid") })),
      password: requiredString(t, "password").min(8, { message: t("password.min") }),
    })
    .strict();

export type TLoginSchema = z.infer<ReturnType<typeof loginSchema>>;
