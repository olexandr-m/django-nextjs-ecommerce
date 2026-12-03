import { TRegisterSchema, TLoginSchema } from "../schemas";
import { ActivateData } from "../types/api";

export const registerCredentials = (overrides?: Partial<TRegisterSchema>): TRegisterSchema => ({
  username: "testuser",
  email: "test@example.com",
  password: "testpass123",
  confirmed_password: "testpass123",
  ...overrides,
});

export const activateCredentials = (overrides?: Partial<ActivateData>): ActivateData => ({
  uid: "test_uid",
  token: "test_token",
  ...overrides,
});

export const loginCredentials = (overrides?: Partial<TLoginSchema>): TLoginSchema => ({
  email: "test@example.com",
  password: "testpass123",
  ...overrides,
});
